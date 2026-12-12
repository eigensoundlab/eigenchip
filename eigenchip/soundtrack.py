# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Daniel Sandner
"""A soundtrack: a folder of pieces, each kept as its source with the versions made of it.

    my-soundtrack/
        soundtrack.json             what is in the folder, and how each version was made
        songs/theme/source.tune     the source: a tune as text, a MIDI file or a sound file
        songs/theme/rock.json       a version of it: a CLIo song ...
        songs/theme/rock.wav        ... and how it sounds
        songs/theme/ambient.json    another version of the same source
        music.json                  the pool: the chosen version of every piece, as CLIo reads it

The folder serves two uses.  A composing or experiment project keeps every source beside its
renderings, so versions can be heard side by side and made again.  A game project takes the
pool: ``music.json`` is the file CLIo and its editor read, and ``uses`` shows where a game
plays each of its songs.

    from eigenchip.soundtrack import Soundtrack
    st = Soundtrack("my-soundtrack", create=True)
    st.add("theme", text="c4 d4 e4 c4 | e4 f4 g4:2", tempo=96)
    st.render("theme", style="rock")
    st.render("theme", style="ambient")
    st.choose("theme", "ambient")
    st.write_pool()
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import shutil

from . import __version__
from .writers import clio

INDEX = "soundtrack.json"
POOL = "music.json"
TUNE = (".tune", ".txt")
MIDI = (".mid", ".midi", ".smf")
NAME = re.compile(r"^[a-z0-9][a-z0-9_]*$")
SETTINGS = ("arranger", "voices", "steps_per_beat", "bars_per_pattern", "expression", "style", "chords", "form",
            "ending", "key", "lead", "chip")


def slug(text):
    out = re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")
    return out or "song"


def seconds(song):
    """How long a CLIo song lasts when played once."""
    steps = sum(clio.track_length(next(iter(song["patterns"][name].values()))) for name in song.get("sequence", []))
    return steps * 60.0 / float(song.get("tempo", 120)) / float(song.get("steps_per_beat", 4))


def synthesizer(clio_home=None):
    """CLIo's song synthesizer: from a CLIo checkout (``clio_home`` or ``CLIO_HOME``), else the copy kept
    for the page in this repository.  ``None`` when neither is there (an installed package has no copy)."""
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    home = clio_home or os.environ.get("CLIO_HOME")
    for path in ([os.path.join(home, "engine", "audio", "synth.py")] if home else []) + [
            os.path.join(here, "web", "vendor", "clio", "clio_synth.py")]:
        if os.path.isfile(path):
            spec = importlib.util.spec_from_file_location("clio_synth", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    return None


def _digest(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:16]


class Soundtrack:
    """The folder at ``path``.  Every change is written to ``soundtrack.json`` at once."""

    def __init__(self, path, create=False, title=None):
        self.path = os.path.abspath(path)
        index = os.path.join(self.path, INDEX)
        if os.path.isfile(index):
            with open(index, "r", encoding="utf-8") as f:
                self.data = json.load(f)
        elif create:
            os.makedirs(self.path, exist_ok=True)
            self.data = {"title": title or os.path.basename(self.path), "songs": {}}
            self._save()
        else:
            raise ValueError("%s is not a soundtrack (it has no %s). Begin one with: eigenchip soundtrack new %s"
                             % (path, INDEX, path))
        self.data.setdefault("songs", {})

    # ------------------------------------------------------------------ #
    def _save(self):
        self.data["eigenchip"] = __version__
        with open(os.path.join(self.path, INDEX), "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=1, ensure_ascii=False)
            f.write("\n")

    def _song(self, name):
        if name not in self.data["songs"]:
            raise ValueError("There is no piece '%s' here. There %s: %s" % (
                name, "is" if len(self.data["songs"]) == 1 else "are", ", ".join(self.data["songs"]) or "none yet"))
        return self.data["songs"][name]

    def folder(self, name):
        return os.path.join(self.path, "songs", name)

    def source(self, name):
        return os.path.join(self.folder(name), self._song(name)["source"])

    # ------------------------------------------------------------------ #
    # pieces
    # ------------------------------------------------------------------ #
    def add(self, name, file=None, text=None, title=None, tempo=None, meter=None):
        """Add a piece: a ``file`` (tune text, MIDI or sound) is copied in, or a tune given as ``text`` is
        written.  Adding under a name that is there replaces the source; its versions stay and are then
        reported as older than their source."""
        if not NAME.match(name or ""):
            raise ValueError("A name is small letters, digits and _ (it is the song's name in music.json): '%s' is not. "
                             "Try '%s'." % (name, slug(name)))
        if (file is None) == (text is None):
            raise ValueError("Give a file or the text of a tune, one of them.")
        if file is not None and not os.path.isfile(file):
            raise ValueError("There is no file %s." % file)
        ext = ".tune" if file is None else os.path.splitext(file)[1].lower()
        ext = ".tune" if ext in TUNE else ext
        if file is None or ext in TUNE:                     # a tune that cannot be read is refused now, not later
            from .readers.tune import read_tune
            if file is not None:
                with open(file, "r", encoding="utf-8") as f:
                    text = f.read()
            if not read_tune(text).notes:
                raise ValueError("That tune has no notes.")
            file = None
        elif ext not in MIDI:
            from .readers import AUDIO_EXTENSIONS
            if ext not in AUDIO_EXTENSIONS:
                raise ValueError("%s is not a tune (.tune), a MIDI file or a sound file." % file)
        os.makedirs(self.folder(name), exist_ok=True)
        old = self.data["songs"].get(name, {})
        if old.get("source") and old["source"] != "source" + ext:
            os.remove(os.path.join(self.folder(name), old["source"]))
        target = os.path.join(self.folder(name), "source" + ext)
        if file is None:
            with open(target, "w", encoding="utf-8") as f:
                f.write(text.strip() + "\n")
        else:
            shutil.copyfile(file, target)
        entry = dict(old, title=title or old.get("title") or name.replace("_", " ").capitalize(), source="source" + ext)
        if tempo:
            entry["tempo"] = float(tempo)
        if meter:
            entry["meter"] = [int(meter[0]), int(meter[1])]
        entry.setdefault("versions", {})
        self.data["songs"][name] = entry
        self._save()
        return entry

    def remove(self, name, version=None):
        """Remove a version of a piece, or without ``version`` the piece with all that was made of it."""
        entry = self._song(name)
        if version is None:
            shutil.rmtree(self.folder(name), ignore_errors=True)
            del self.data["songs"][name]
        else:
            if version not in entry["versions"]:
                raise ValueError("'%s' has no version '%s'." % (name, version))
            for ext in (".json", ".wav"):
                path = os.path.join(self.folder(name), version + ext)
                if os.path.isfile(path):
                    os.remove(path)
            del entry["versions"][version]
            if entry.get("chosen") == version:
                entry.pop("chosen")
        self._save()

    # ------------------------------------------------------------------ #
    # versions
    # ------------------------------------------------------------------ #
    def _open(self, name):
        from .app import Session
        entry, path = self._song(name), self.source(name)
        ext = os.path.splitext(path)[1].lower()
        tempo, meter = entry.get("tempo"), tuple(entry.get("meter") or (4, 4))
        session = Session()
        if ext in TUNE:
            with open(path, "r", encoding="utf-8") as f:
                session.open_tune(f.read(), tempo or 100.0, meter, entry["title"])
        elif ext in MIDI:
            with open(path, "rb") as f:
                session.open_midi(f.read(), entry["title"])
        else:
            from .readers import read
            session.score, session.kind = read(path, tempo=tempo, meter=meter if entry.get("meter") else None), "audio"
            session.score.title = session.score.title or entry["title"]
        return session

    def render(self, name, version=None, wav=True, clio_home=None, synth=None, mute=(), **settings):
        """Make a version of a piece and keep it beside the source: the CLIo song, and its sound when
        CLIo's synthesizer is at hand (``synth``, or found as ``synthesizer`` finds it).  ``settings`` are
        those of ``Session.arrange`` (arranger, voices, style, chords, form, ending, key, lead, chip...).
        A tune is expanded unless another arranger is named; the voices named in ``mute`` are left out.  ``version`` names it; left out, the style
        or the arranger does."""
        self._known(settings)
        self._song(name)
        session = self._open(name)
        settings = {k: v for k, v in settings.items() if v not in (None, "", False)}
        if session.tune:
            settings.setdefault("arranger", "expand")
        view = session.arrange(**settings)
        song = json.loads(session.song_json(mute)) if mute else session.song
        return self._store(name, version or self._named(view, settings), song, settings, view.get("key"),
                           (synth or synthesizer(clio_home)) if wav else None, mute)

    def keep(self, session, name, version=None, title=None, synth=None, mute=(), found_key=None, **settings):
        """Keep what a ``Session`` holds - the page's way in: its source becomes the piece ``name`` (a tune
        as text, anything else as the notes that were read or heard, a MIDI file), and the song it has
        arranged becomes a version, exactly as it is, without the voices named in ``mute``.  ``settings``
        are those it was arranged with, so that it can be made again; ``found_key`` is the key it was found
        to be in.  A piece that is there keeps its
        other versions; its source is replaced only when it differs."""
        self._known(settings)
        if session.song is None:
            raise ValueError("Arrange the piece first.")
        settings = {k: v for k, v in settings.items() if v not in (None, "", False)}
        title = title or self.data["songs"].get(name, {}).get("title") or session.score.title
        scratch = os.path.join(self.path, ".keep.tune" if session.tune else ".keep.mid")
        try:
            if session.tune:
                with open(scratch, "w", encoding="utf-8") as f:
                    f.write(session._tune_text().strip() + "\n")
            else:
                with open(scratch, "wb") as f:
                    f.write(session.midi_bytes())
            old = self.data["songs"].get(name)
            same = (old and old["source"] == "source" + os.path.splitext(scratch)[1]
                    and os.path.isfile(self.source(name)) and _digest(self.source(name)) == _digest(scratch))
            if not same:
                self.add(name, file=scratch, title=title, tempo=session.written.tempo if session.tune else None,
                         meter=session.written.meter if session.tune else None)
        finally:
            if os.path.isfile(scratch):
                os.remove(scratch)
        view = {"arranger": settings.get("arranger", "roles-arp"), "style": settings.get("style")}
        song = json.loads(session.song_json(mute)) if mute else session.song
        return self._store(name, version or self._named(view, settings), song, settings, found_key, synth, mute)

    @staticmethod
    def _known(settings):
        unknown = [k for k in settings if k not in SETTINGS]
        if unknown:
            raise ValueError("Unknown setting: %s. Known: %s" % (", ".join(unknown), ", ".join(SETTINGS)))

    @staticmethod
    def _named(view, settings):
        if view["arranger"] != "expand":
            return view["arranger"]
        return "-".join([view.get("style") or "plain"] + (["chip"] if settings.get("chip") else [])
                        + ([settings["lead"]] if settings.get("lead") else []))

    def _store(self, name, version, song, settings, key, synth, mute=()):
        entry = self._song(name)
        version = slug(version)
        if version == "source":
            raise ValueError("A version cannot be called 'source'.")
        song = dict(song, title=entry["title"])
        base = os.path.join(self.folder(name), version)
        with open(base + ".json", "w", encoding="utf-8") as f:
            f.write(clio.dumps(song))
        facts = {"settings": settings, "source": _digest(self.source(name)), "eigenchip": __version__,
                 "seconds": round(seconds(song), 1), "tempo": song.get("tempo"), "key": key,
                 "voices": list(song["instruments"]), "needs": song.get("needs"), "wav": False}
        if mute:
            facts["mute"] = sorted(mute)                    # voices left out: left out again when it is made again
        if synth is not None:
            synth.write_wav(base + ".wav", synth.render_song(song))
            facts["wav"] = True
        elif os.path.isfile(base + ".wav"):
            os.remove(base + ".wav")                        # the sound of an older making would mislead
        entry["versions"][version] = facts
        entry.setdefault("chosen", version)
        self._save()
        return version, facts

    def again(self, name, wav=True, clio_home=None, synth=None):
        """Make every version of a piece again as it was made before: after its source has changed, or
        with a newer eigenchip.  Returns the names of the versions."""
        versions = dict(self._song(name)["versions"])
        for version, facts in versions.items():
            try:
                self.render(name, version, wav=wav, clio_home=clio_home, synth=synth, mute=facts.get("mute") or (),
                            **facts.get("settings", {}))
            except ValueError as err:
                raise ValueError("%s/%s cannot be made again as it was: %s" % (name, version, err))
        return list(versions)

    def choose(self, name, version):
        """Which version of a piece goes into the pool."""
        entry = self._song(name)
        if version not in entry["versions"]:
            raise ValueError("'%s' has no version '%s'. It has: %s" % (name, version, ", ".join(entry["versions"]) or "none"))
        entry["chosen"] = version
        self._save()

    def song(self, name, version=None):
        """A version as a CLIo song (the chosen one when ``version`` is left out)."""
        entry = self._song(name)
        version = version or entry.get("chosen")
        if not version:
            raise ValueError("Nothing has been made of '%s' yet." % name)
        with open(os.path.join(self.folder(name), version + ".json"), "r", encoding="utf-8") as f:
            return json.load(f)

    # ------------------------------------------------------------------ #
    # the whole
    # ------------------------------------------------------------------ #
    def overview(self):
        """A row for every piece: name, title, source, chosen, the tempo and meter given with a tune, and its
        versions with their facts."""
        return [{"name": name, "title": entry["title"], "source": entry["source"], "chosen": entry.get("chosen"),
                 "tempo": entry.get("tempo"), "meter": entry.get("meter"),
                 "versions": [dict(facts, version=v) for v, facts in entry["versions"].items()]}
                for name, entry in self.data["songs"].items()]

    def problems(self):
        """What is not in order, in plain words: missing files, versions older than their source, songs that
        do not pass CLIo's rules, pieces of which nothing has been made."""
        out = []
        for name, entry in self.data["songs"].items():
            if not os.path.isfile(self.source(name)):
                out.append("%s: its source (%s) is missing" % (name, entry["source"]))
                continue
            if not entry["versions"]:
                out.append("%s: nothing has been made of it yet" % name)
            now = _digest(self.source(name))
            for version, facts in entry["versions"].items():
                path = os.path.join(self.folder(name), version + ".json")
                if not os.path.isfile(path):
                    out.append("%s/%s: the song file is missing" % (name, version))
                    continue
                if facts.get("source") != now:
                    out.append("%s/%s: older than its source - make it again" % (name, version))
                with open(path, "r", encoding="utf-8") as f:
                    for problem in clio.validate(json.load(f)):
                        out.append("%s/%s: %s" % (name, version, problem))
        return out

    def files(self):
        """``{path: digest}`` of every file of the soundtrack, paths with ``/`` from its folder."""
        out = {}
        for top in (INDEX, POOL):
            if os.path.isfile(os.path.join(self.path, top)):
                out[top] = _digest(os.path.join(self.path, top))
        for where, _dirs, names in os.walk(os.path.join(self.path, "songs")):
            for name in names:
                full = os.path.join(where, name)
                out[os.path.relpath(full, self.path).replace(os.sep, "/")] = _digest(full)
        return dict(sorted(out.items()))

    def archive(self):
        """The whole soundtrack as the bytes of a zip file, in a folder named after it."""
        import io
        import zipfile
        top, blob = slug(self.data.get("title") or "soundtrack"), io.BytesIO()
        with zipfile.ZipFile(blob, "w", zipfile.ZIP_DEFLATED) as z:
            for path in self.files():
                z.write(os.path.join(self.path, path), top + "/" + path)
        return blob.getvalue()

    def view(self):
        """Everything a page shows: title, pieces with their versions, what is out of order, the files."""
        return {"title": self.data.get("title", ""), "pieces": self.overview(), "problems": self.problems(),
                "files": self.files()}

    def pool(self):
        """``{name: song}`` with the chosen version of every piece that has one: the content of music.json."""
        return {name: self.song(name) for name, entry in self.data["songs"].items() if entry.get("chosen")}

    def write_pool(self, into=None, replace=False):
        """Write the pool to ``music.json`` in this folder, or add it to the ``music.json`` of the game
        folder ``into``.  Songs a game has under the same name are left alone unless ``replace``; nothing
        else in the game is touched.  Returns ``(path, added, replaced, kept)`` - lists of names."""
        pool = self.pool()
        if into is None:
            path, music = os.path.join(self.path, POOL), {}
        else:
            if not os.path.isdir(into):
                raise ValueError("There is no folder %s." % into)
            path, music = os.path.join(into, POOL), {}
            if os.path.isfile(path):
                with open(path, "r", encoding="utf-8") as f:
                    music = json.load(f)
        added, replaced, kept = [], [], []
        for name, song in pool.items():
            if name not in music:
                added.append(name)
            elif music[name] == song:
                continue
            elif replace:
                replaced.append(name)
            else:
                kept.append(name)
                continue
            music[name] = song
        with open(path, "w", encoding="utf-8") as f:
            json.dump(music, f, indent=1, ensure_ascii=False)
            f.write("\n")
        return path, added, replaced, kept


# ---------------------------------------------------------------------- #
# a game's music in its context
# ---------------------------------------------------------------------- #
def _walk(node, file, near, found, key=None):
    """Collect ``(song name or None, where)``.  ``near`` names the nearest thing around ``node``: its own
    name, title or id, else that of what it is in, else the key it is kept under."""
    if isinstance(node, dict):
        own = [node[k] for k in ("name", "title", "id") if isinstance(node.get(k), str) and node[k]]
        near = own[0] if own else near if near is not None else key
        for k, value in node.items():
            if "music" in k and k not in ("music_sound", "music_form"):
                where = "%s: %s%s" % (os.path.splitext(file)[0], near or "(the whole)",
                                      "" if k == "music" else " (%s)" % k.replace("_", " "))
                if isinstance(value, str) and value:
                    found.append((value, where))
                    continue
                if isinstance(value, dict) and isinstance(value.get("generate"), dict):
                    g = value["generate"]
                    found.append((None, "%s - generated, %s, seed %s" % (where, g.get("mood", "mystery"), g.get("seed", 0))))
                    continue
            _walk(value, file, near, found, k)
    elif isinstance(node, list):
        for value in node:
            _walk(value, file, near, found, key)


def uses(game):
    """Where a CLIo game plays its music, read from the game's own files.

    Returns ``{"songs": {name: {"title", "seconds", "needs", "generated", "where": [...]}}, "generated": [...],
    "missing": {name: [where...]}, "unused": [names]}``: every song of ``music.json`` with the places
    that name it, the places that have music generated, the names that are used but are not in
    ``music.json``, and the songs nothing names.  A place is found wherever a key with "music" in it
    holds a name, so new kinds of places in later CLIo versions are found too."""
    if not os.path.isdir(game):
        raise ValueError("There is no folder %s." % game)
    music = {}
    if os.path.isfile(os.path.join(game, POOL)):
        with open(os.path.join(game, POOL), "r", encoding="utf-8") as f:
            music = json.load(f)
    found = []
    for file in sorted(os.listdir(game)):
        if not file.endswith(".json") or file == POOL or file == INDEX:
            continue
        try:
            with open(os.path.join(game, file), "r", encoding="utf-8") as f:
                _walk(json.load(f), file, None, found)
        except (OSError, ValueError):
            continue
    songs = {}
    for name, song in music.items():
        playable = isinstance(song, dict) and "patterns" in song
        songs[name] = {"title": song.get("title", name) if isinstance(song, dict) else name,
                       "seconds": round(seconds(song), 1) if playable else None,
                       "needs": song.get("needs") if isinstance(song, dict) else None,
                       "generated": ("%s, seed %s" % (song["generate"].get("mood", "mystery"), song["generate"].get("seed", 0))
                                     if isinstance(song, dict) and isinstance(song.get("generate"), dict) else None),
                       "where": [where for used, where in found if used == name]}
    missing = {}
    for used, where in found:
        if used is not None and used not in music:
            missing.setdefault(used, []).append(where)
    return {"songs": songs, "generated": [where for used, where in found if used is None], "missing": missing,
            "unused": [name for name, row in songs.items() if not row["where"]]}
