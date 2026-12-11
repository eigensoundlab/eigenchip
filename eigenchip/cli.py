# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Daniel Sandner
"""Command line.

    eigenchip info song.mid
    eigenchip convert song.mid -o song.json [--arranger roles-arp] [--name theme]
    eigenchip compare song.mid [--melody 0 --bass 2]
    eigenchip render song.json song.wav --clio /path/to/CLIo

Sound files (wav, ogg, mp3, flac, m4a...) work wherever a MIDI file does; they
are transcribed first, which needs NumPy (and ffmpeg for anything but WAV):

    eigenchip transcribe song.ogg -o song.mid [--transcriber nmf] [--tempo 96]
    eigenchip convert song.mp3 -o song.json --tempo 96

A soundtrack is a folder of pieces, each kept as its source with the versions made of it
(``eigenchip/soundtrack.py``); its ``music.json`` is the pool a CLIo game takes songs from:

    eigenchip soundtrack new my-soundtrack
    eigenchip soundtrack add my-soundtrack theme --tune "c4 d4 e4 c4 | e4 f4 g4:2" --tempo 96
    eigenchip soundtrack make my-soundtrack theme --style rock
    eigenchip soundtrack list my-soundtrack
    eigenchip soundtrack pool my-soundtrack [--into path/to/game]
    eigenchip soundtrack uses path/to/game
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__, metrics
from .arrangers import ARRANGERS, DEFAULT, arrange
from .ir import pitch_name, quantize
from .audio.transcribe import DEFAULT as T_DEFAULT
from .audio.transcribe import TRANSCRIBERS
from .arrangers.common import MAX_VOICES
from .readers import read
from .writers import clio


def _fmt(value):
    return "  -  " if value is None else "%.2f" % value


def _read(args):
    """Read the input; the audio options are ignored for MIDI."""
    meter = None
    if getattr(args, "meter", None):
        num, _, den = args.meter.partition("/")
        meter = (int(num), int(den or 4))
    score = read(args.input, transcriber=getattr(args, "transcriber", None), tempo=getattr(args, "tempo", None),
                 offset=getattr(args, "offset", None), meter=meter,
                 drums=False if getattr(args, "no_drums", False) else None, voices=getattr(args, "lines", None),
                 quality=getattr(args, "quality", None), clean=getattr(args, "clean", None),
                 effects=False if getattr(args, "no_effects", False) else None)
    if score.info.get("source") == "audio":
        info = score.info
        print("transcribed with '%s': %d notes and %d drum hits, tempo %.1f bpm (%s), first beat at %.2f s" % (
            info.get("transcriber"), sum(1 for n in score.notes if not n.drum), info.get("drum_hits", 0),
            score.tempo, "given" if info.get("tempo_given") else "estimated", info.get("offset", 0.0)),
            file=sys.stderr)
        if info.get("cleaned_away"):
            print("cleaning (%s) removed %d notes" % (info.get("clean"), info["cleaned_away"]), file=sys.stderr)
        if info.get("effects"):
            kinds = [e["kind"] for e in info["effects"]]
            print("effects: " + ", ".join("%d %s%s" % (kinds.count(k), k, "" if kinds.count(k) == 1 else "s")
                                          for k in ("riser", "fall", "swell", "impact") if k in kinds), file=sys.stderr)
        if not info.get("tempo_given") and info.get("grid_agreement", 1.0) < 0.6:
            print("warning: the notes do not sit well on a grid at this tempo (agreement %.2f). "
                  "If it sounds wrong, give --tempo." % info["grid_agreement"], file=sys.stderr)
    return score


def cmd_info(args):
    score = _read(args)
    grid = quantize(score, args.steps_per_beat)
    mean_poly, max_poly = metrics.polyphony(grid)
    print("%s" % (score.title or args.input))
    print("  tempo %.1f bpm, meter %d/%d, %d notes, %.1f beats" % (
        score.tempo, score.meter[0], score.meter[1], len(score.notes), score.length))
    print("  polyphony: mean %.1f, max %d    quantisation error: %.3f steps" % (mean_poly, max_poly, grid.error))
    for key in ("tempo_changes", "meter_changes"):
        if score.info.get(key):
            print("  note: %d %s ignored (one tempo and one meter are kept)" % (score.info[key], key.replace("_", " ")))
    from .arrangers.common import channel_stats
    from .arrangers.roles import pick_roles
    lead, bass, stats = pick_roles(grid)
    for ch, st in sorted(channel_stats(grid).items()):
        role = "lead?" if ch == lead else "bass?" if ch == bass else ""
        print("  ch %2d %-18s %4d notes  mean %-4s mono %.2f  %s" % (
            ch, (score.names.get(ch) or "")[:18], st["notes"], pitch_name(int(round(st["mean_pitch"]))),
            st["monophony"], role))
    if grid.drums:
        print("  drums: %d hits" % len(grid.drums))
    return 0


def cmd_transcribe(args):
    from .midi import write_midi
    from .readers import is_audio
    if not is_audio(args.input):
        raise ValueError("transcribe expects a sound file; %s is already notes" % args.input)
    score = _read(args)
    pitches = [n.pitch for n in score.notes if not n.drum]
    if args.output:
        write_midi(args.output, score)
    hits = len(score.notes) - len(pitches)
    print("%s%s: %d notes%s%s, %.1f beats at %.1f bpm" % (
        args.input, (" -> " + args.output) if args.output else "", len(pitches),
        (" from %s to %s" % (pitch_name(min(pitches)), pitch_name(max(pitches)))) if pitches else "",
        (" and %d drum hits" % hits) if hits else "", score.length, score.tempo))
    return 0


def cmd_convert(args):
    score = _read(args)
    grid = quantize(score, args.steps_per_beat)
    arr = arrange(grid, args.arranger, args.voices)
    song = clio.to_song(arr, grid, args.bars_per_pattern, args.title, expression=args.expression)
    problems = clio.validate(song)
    if problems:
        print("internal error, the song is not valid:\n  " + "\n  ".join(problems), file=sys.stderr)
        return 1
    text = clio.dumps(song, args.name)
    if args.output in (None, "-"):
        sys.stdout.write(text)
    else:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
        seq = song["sequence"]
        print("%s -> %s  (%s, %d voices, %d patterns, %d unique)" % (
            args.input, args.output, arr.name, len(arr.voices), len(seq), len(set(seq))), file=sys.stderr)
    return 0


def cmd_compare(args):
    score = _read(args)
    grid = quantize(score, args.steps_per_beat)
    truth = {}
    if args.melody is not None:
        truth["melody"] = args.melody
    if args.bass is not None:
        truth["bass"] = args.bass
    print("%-10s %s" % ("arranger", "  ".join("%-9s" % c[:9] for c in metrics.COLUMNS)))
    for name in ARRANGERS:
        arr = arrange(grid, name, args.voices)
        song = clio.to_song(arr, grid, args.bars_per_pattern)
        res = metrics.evaluate(grid, arr, song, truth)
        print("%-10s %s" % (name, "  ".join("%-9s" % _fmt(res[c]) for c in metrics.COLUMNS)))
    if not truth:
        print("(give --melody CH and --bass CH to score melody_recall and bass_recall)")
    return 0


def cmd_render(args):
    home = args.clio or os.environ.get("CLIO_HOME")
    if not home or not os.path.isdir(os.path.join(home, "engine", "audio")):
        print("Rendering uses CLIo's synthesizer. Point --clio (or CLIO_HOME) at a CLIo checkout.", file=sys.stderr)
        return 2
    sys.path.insert(0, home)
    from engine.audio import synth          # noqa: E402  (CLIo, not a dependency of this package)
    with open(args.input, "r", encoding="utf-8") as f:
        song = json.load(f)
    if "patterns" not in song and len(song) == 1:
        song = next(iter(song.values()))
    samples = synth.render_song(song)
    synth.write_wav(args.output, samples, repeat=max(1, args.loops))
    print("%s -> %s (%.1f s)" % (args.input, args.output, len(samples) * args.loops / float(synth.RATE)), file=sys.stderr)
    return 0


def _time(sec):
    return "  -  " if sec is None else "%d:%02d" % (int(sec) // 60, int(sec) % 60)


def cmd_soundtrack(args):
    from .soundtrack import Soundtrack, uses
    do = args.action
    if do == "uses":
        found = uses(args.folder)
        print("%-22s %-6s %s" % ("song", "length", "played in"))
        for name, row in found["songs"].items():
            print("%-22s %-6s %s%s" % (name[:22], _time(row["seconds"]), "; ".join(row["where"]) or "(nowhere)",
                                        "   [generated: %s]" % row["generated"] if row["generated"] else ""))
        for where in found["generated"]:
            print("%-22s %-6s %s" % ("(generated)", "", where))
        for name, places in found["missing"].items():
            print("missing: '%s' is not in music.json, but is named in %s" % (name, "; ".join(places)))
        if found["unused"]:
            print("not used anywhere: " + ", ".join(found["unused"]))
        return 1 if args.check and found["missing"] else 0
    if do == "new":
        st = Soundtrack(args.folder, create=True, title=args.title)
        print("%s: a soundtrack with %d pieces" % (st.path, len(st.data["songs"])))
        return 0
    st = Soundtrack(args.folder)
    if do == "add":
        meter = None
        if args.meter:
            num, _, den = args.meter.partition("/")
            meter = (int(num), int(den or 4))
        entry = st.add(args.name, file=args.file, text=args.tune, title=args.title, tempo=args.tempo, meter=meter)
        print("added %s (%s) as songs/%s/%s" % (args.name, entry["title"], args.name, entry["source"]))
    elif do == "make":
        names = [args.name] if args.name != "all" else list(st.data["songs"])
        for name in names if args.again else []:
            print("%s: made again - %s" % (name, ", ".join(st.again(name, not args.no_wav, args.clio)) or "it has no versions"))
        for name in [] if args.again else names:
            version, facts = st.render(name, args.version, wav=not args.no_wav, clio_home=args.clio,
                                       arranger=args.arranger, voices=args.voices, style=args.style, chords=args.chords,
                                       form=args.form, ending=args.ending, key=args.key, lead=args.lead, chip=args.chip)
            print("%s/%s: %s, %s%s" % (name, version, _time(facts["seconds"]), ", ".join(facts["voices"]),
                                       "" if facts["wav"] or args.no_wav else
                                       "  (no sound file: CLIo's synthesizer was not found; give --clio)"))
    elif do == "choose":
        st.choose(args.name, args.version)
        print("%s: '%s' goes into the pool" % (args.name, args.version))
    elif do == "remove":
        st.remove(args.name, args.version)
        print("removed %s%s" % (args.name, "/" + args.version if args.version else ""))
    elif do == "list":
        print("%s - %d pieces" % (st.data.get("title", ""), len(st.data["songs"])))
        for row in st.overview():
            print("%s  (%s, from %s)" % (row["name"], row["title"], row["source"]))
            for v in row["versions"]:
                print("  %s %-20s %s  %-10s %s%s" % (
                    "*" if v["version"] == row["chosen"] else " ", v["version"][:20], _time(v["seconds"]),
                    v.get("key") or "", ", ".join(v["voices"]), "   needs " + v["needs"] if v.get("needs") else ""))
        print("* goes into the pool (music.json)")
    elif do == "pool":
        path, added, replaced, kept = st.write_pool(args.into, args.replace)
        print("%s: %d added, %d replaced" % (path, len(added), len(replaced)))
        if kept:
            print("left as they were (the game has its own; --replace overwrites): " + ", ".join(kept))
    if do in ("list", "check", "pool"):
        problems = st.problems()
        for problem in problems:
            print("check: " + problem)
        if do == "check":
            print("%d pieces, %s" % (len(st.data["songs"]), "%d to look at" % len(problems) if problems else "all in order"))
            return 1 if problems else 0
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="eigenchip", description="Reduce music to a few chip voices.")
    ap.add_argument("--version", action="version", version="eigenchip %s" % __version__)
    sub = ap.add_subparsers(dest="command")

    def audio(p):
        g = p.add_argument_group("sound files only")
        g.add_argument("--transcriber", choices=sorted(TRANSCRIBERS), help="how to find the notes (default %s)" % T_DEFAULT)
        g.add_argument("--tempo", type=float, help="tempo in bpm, if you know it (otherwise estimated)")
        g.add_argument("--offset", type=float, help="seconds from the start of the file to the first beat")
        g.add_argument("--meter", help="time signature, e.g. 3/4 (default 4/4; it cannot be heard reliably)")
        g.add_argument("--no-drums", action="store_true", help="do not look for kick, snare and hi-hat")
        g.add_argument("--lines", type=int, metavar="N",
                       help="sort the notes into up to N lines (default 5; 0 leaves them on one channel)")
        g.add_argument("--quality", choices=("fast", "standard", "fine"),
                       help="how closely to listen: fast is about twice as quick and a little worse, "
                            "fine about three times slower and a little better (default standard)")
        g.add_argument("--clean", choices=("off", "light", "strict"),
                       help="how hard to tidy the notes: light removes likely mistakes, strict also faint and "
                            "very short notes, at the cost of some real ones (default light)")
        g.add_argument("--no-effects", action="store_true",
                       help="do not look for risers, falls, swells and impacts")

    def common(p):
        p.add_argument("input")
        p.add_argument("--steps-per-beat", type=int, default=4, help="grid resolution (default 4 = sixteenths)")
        p.add_argument("--voices", type=int, default=3, choices=range(1, MAX_VOICES + 1), metavar="N",
                       help="pitched voices, 1 to %d (default 3, as on a classic sound chip)" % MAX_VOICES)
        p.add_argument("--expression", choices=clio.EXPRESSION, default="full",
                       help="full: notes follow the loudness of the source, sweeps slide (the song needs CLIo 2.1); "
                            "plain: one level, sweeps in steps, plays on CLIo 2.0 (default full)")
        p.add_argument("--bars-per-pattern", type=int, default=4)
        audio(p)

    p = sub.add_parser("info", help="describe a file and guess the roles of its channels")
    p.add_argument("input")
    p.add_argument("--steps-per-beat", type=int, default=4)
    audio(p)
    p.set_defaults(fn=cmd_info)

    p = sub.add_parser("transcribe", help="turn a sound file into MIDI (what the audio reader heard)")
    p.add_argument("input")
    p.add_argument("-o", "--output", help="MIDI file to write")
    audio(p)
    p.set_defaults(fn=cmd_transcribe)

    p = sub.add_parser("convert", help="convert to a CLIo song")
    common(p)
    p.add_argument("-o", "--output", help="output file (default: standard output)")
    p.add_argument("--arranger", default=DEFAULT, choices=sorted(ARRANGERS))
    p.add_argument("--name", help="wrap the song as {name: song} for pasting into music.json")
    p.add_argument("--title")
    p.set_defaults(fn=cmd_convert)

    p = sub.add_parser("compare", help="run every arranger and print the scores")
    common(p)
    p.add_argument("--melody", type=int, help="channel that holds the melody (for melody_recall)")
    p.add_argument("--bass", type=int, help="channel that holds the bass (for bass_recall)")
    p.set_defaults(fn=cmd_compare)

    p = sub.add_parser("render", help="render a converted song to WAV using CLIo's synthesizer")
    p.add_argument("input")
    p.add_argument("output")
    p.add_argument("--clio", help="path to a CLIo checkout (or set CLIO_HOME)")
    p.add_argument("--loops", type=int, default=1)
    p.set_defaults(fn=cmd_render)

    p = sub.add_parser("soundtrack", help="a folder of pieces with their versions, and the pool of songs for a game")
    p.add_argument("action", choices=("new", "add", "make", "choose", "remove", "list", "check", "pool", "uses"),
                   help="new: begin one; add: a piece from a file or a tune; make: a version of a piece (or of 'all'); "
                        "choose: the version that goes into the pool; list; check; pool: write music.json; "
                        "uses: where a CLIo game plays its songs (the folder is the game's)")
    p.add_argument("folder", help="the soundtrack's folder (for 'uses': a game's folder)")
    p.add_argument("name", nargs="?", help="the piece: its name in music.json")
    p.add_argument("version", nargs="?", help="a name for the version (default: the style or the arranger)")
    p.add_argument("--file", help="add: a tune as text (.tune), a MIDI file or a sound file")
    p.add_argument("--tune", help="add: the tune itself, such as \"c4 d4 e4 c4 | e4 f4 g4:2\"")
    p.add_argument("--title")
    p.add_argument("--tempo", type=float)
    p.add_argument("--meter", help="such as 3/4")
    from .arrangers.common import LEADS
    p.add_argument("--arranger", choices=sorted(ARRANGERS), help="make: default expand for a tune, else %s" % DEFAULT)
    p.add_argument("--voices", type=int, choices=range(1, MAX_VOICES + 1), metavar="N")
    p.add_argument("--style", help="make: a style, a mood or a genre, such as march, dark, rock, ambient")
    p.add_argument("--chords", help="make: chords such as \"C | G | Am F\"")
    p.add_argument("--form", help="make: such as \"A A B A\" or \"(A) A B- A+\"")
    p.add_argument("--key", help="make: such as Am or \"E phrygian\"")
    p.add_argument("--lead", choices=sorted(LEADS), help="make: the sound of the tune")
    p.add_argument("--ending", action="store_true", help="make: a closing bar; the song is played once")
    p.add_argument("--chip", action="store_true", help="make: a genre on the plain chip instruments")
    p.add_argument("--again", action="store_true",
                   help="make: every version anew as it was made before (after the source has changed)")
    p.add_argument("--no-wav", action="store_true", help="make: the song only, no sound file")
    p.add_argument("--clio", help="make: a CLIo checkout whose synthesizer makes the sound (or set CLIO_HOME)")
    p.add_argument("--into", help="pool: a game's folder; its music.json gets the songs it does not have")
    p.add_argument("--replace", action="store_true", help="pool: also overwrite songs the game has under the same name")
    p.add_argument("--check", action="store_true", help="uses: fail when a place names a song that is not there")
    p.set_defaults(fn=cmd_soundtrack)

    args = ap.parse_args(argv)
    if not getattr(args, "fn", None):
        ap.print_help()
        return 0
    if args.command == "soundtrack" and args.action in ("add", "make", "choose") and not args.name:
        ap.error("soundtrack %s needs the name of a piece" % args.action)
    if args.command == "soundtrack" and args.action == "choose" and not args.version:
        ap.error("soundtrack choose needs the version")
    if args.command == "soundtrack" and args.action == "remove" and not args.name:
        ap.error("soundtrack remove needs the name of a piece")
    try:
        return args.fn(args)
    except (OSError, ValueError) as e:
        print("eigenchip: %s" % e, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
