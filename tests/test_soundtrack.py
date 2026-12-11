# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 Daniel Sandner
"""A soundtrack: sources with their versions, the pool, and a game's music in its context."""
import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from eigenchip import cli                                       # noqa: E402
from eigenchip.soundtrack import Soundtrack, seconds, synthesizer, uses   # noqa: E402
from eigenchip.writers import clio                              # noqa: E402

TUNE = "e4 e4 f4 g4 | g4 f4 e4 d4 | c4 c4 d4 e4 | e4:1.5 d4:.5 d4:2 || d4 d4 e4 c4 | d4 e4 f4 e4 | d4 e4 f4 d4 | c4 d4 g3:2"
ROUND = os.path.join(ROOT, "corpus", "frere_jacques.mid")


class SoundtrackTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dir, True)
        self.st = Soundtrack(os.path.join(self.dir, "st"), create=True, title="Trial")

    def path(self, *parts):
        return os.path.join(self.st.path, *parts)

    def test_a_source_is_kept_beside_the_versions_made_of_it(self):
        st = self.st
        st.add("theme", text=TUNE, tempo=104, title="Ode")
        st.add("round", file=ROUND)
        rock, facts = st.render("theme", style="rock", wav=False)
        self.assertEqual((rock, facts["key"], facts["wav"]), ("rock", "C major", False))
        long, facts_long = st.render("theme", "long", style="ambient", form="(A) A B- A+", wav=False)
        self.assertGreater(facts_long["seconds"], facts["seconds"] * 1.5)      # four parts against the two written
        self.assertEqual(facts_long["settings"], {"style": "ambient", "form": "(A) A B- A+", "arranger": "expand"})
        st.render("round", voices=4, wav=False)                                 # a MIDI file is reduced, not expanded
        self.assertEqual(sorted(os.listdir(self.path("songs", "theme"))), ["long.json", "rock.json", "source.tune"])
        self.assertEqual(os.listdir(self.path("songs", "round")).count("source.mid"), 1)
        for name, version in (("theme", "rock"), ("theme", "long"), ("round", None)):
            song = st.song(name, version)
            self.assertEqual(clio.validate(song), [])
            self.assertEqual(song["title"], st.data["songs"][name]["title"])
        self.assertEqual(st.problems(), [])
        # what is on the disk is all there is: opened anew, the soundtrack is the same
        again = Soundtrack(st.path)
        self.assertEqual(again.overview(), st.overview())
        self.assertEqual([(r["name"], r["chosen"], [v["version"] for v in r["versions"]]) for r in again.overview()],
                         [("theme", "rock", ["rock", "long"]), ("round", "roles_arp", ["roles_arp"])])

    def test_the_pool_is_a_music_json_of_the_chosen_versions(self):
        st = self.st
        st.add("theme", text=TUNE)
        st.render("theme", style="march", wav=False)
        st.render("theme", style="dark", wav=False)
        st.choose("theme", "dark")
        path, added, replaced, kept = st.write_pool()
        self.assertEqual((os.path.basename(path), added, replaced, kept), ("music.json", ["theme"], [], []))
        with open(path, encoding="utf-8") as f:
            self.assertEqual(json.load(f), {"theme": st.song("theme", "dark")})
        # into a game: what the game has is left alone unless asked, and nothing else is touched
        game = os.path.join(self.dir, "game")
        os.mkdir(game)
        own = {"theme": {"title": "The game's own", "generate": {"mood": "calm", "seed": 1}}, "other": {"generate": {}}}
        with open(os.path.join(game, "music.json"), "w", encoding="utf-8") as f:
            json.dump(own, f)
        st.add("march", text="c4 e4 g4 c5")
        st.render("march", style="march", wav=False)
        self.assertEqual(st.write_pool(game)[1:], (["march"], [], ["theme"]))
        with open(os.path.join(game, "music.json"), encoding="utf-8") as f:
            music = json.load(f)
        self.assertEqual((music["theme"], music["other"], sorted(music)), (own["theme"], own["other"], ["march", "other", "theme"]))
        self.assertEqual(st.write_pool(game, replace=True)[1:], ([], ["theme"], []))
        self.assertEqual(st.write_pool(game, replace=True)[1:], ([], [], []))             # nothing left to do
        self.assertEqual(os.listdir(game), ["music.json"])

    def test_what_is_out_of_order_is_said(self):
        st = self.st
        st.add("theme", text=TUNE)
        self.assertEqual(st.problems(), ["theme: nothing has been made of it yet"])
        st.render("theme", style="waltz", wav=False)
        st.render("theme", "two", style="rock", form="A B A", wav=False)
        st.add("theme", text="c4 d4 e4 f4 | g4:4")                   # the source is changed: its versions are older
        self.assertEqual(st.problems(), ["theme/waltz: older than its source - make it again",
                                         "theme/two: older than its source - make it again"])
        with self.assertRaisesRegex(ValueError, "theme/two cannot be made again as it was"):   # there is no part B now
            st.again("theme", wav=False)
        st.remove("theme", "two")
        self.assertEqual((st.again("theme", wav=False), st.problems()), (["waltz"], []))
        os.remove(self.path("songs", "theme", "waltz.json"))
        self.assertEqual(st.problems(), ["theme/waltz: the song file is missing"])
        for bad, said in ((dict(name="Main Theme", text=TUNE), "Try 'main_theme'"), (dict(name="x", text="h4"), "not a note"),
                          (dict(name="x", file=__file__), "not a tune"), (dict(name="x"), "one of them")):
            with self.assertRaisesRegex(ValueError, said):
                st.add(**bad)
        with self.assertRaisesRegex(ValueError, "Unknown setting: stile"):
            st.render("theme", stile="rock")
        with self.assertRaisesRegex(ValueError, "no piece 'nothing'"):
            st.render("nothing")
        with self.assertRaisesRegex(ValueError, "not a soundtrack"):
            Soundtrack(self.dir)
        st.remove("theme")
        self.assertEqual((st.overview(), os.path.isdir(self.path("songs", "theme"))), ([], False))

    def test_a_version_has_its_sound_when_the_synthesizer_is_there(self):
        synth = synthesizer()
        if synth is None:
            self.skipTest("CLIo's synthesizer is not at hand")
        st = self.st
        st.add("theme", text="c4 e4 g4 c5 | g4 e4 c4:2", tempo=120)
        _, facts = st.render("theme", style="plain")
        self.assertTrue(facts["wav"])
        size = os.path.getsize(self.path("songs", "theme", "plain.wav"))
        self.assertAlmostEqual((size - 44) / 2.0 / synth.RATE, seconds(st.song("theme")), delta=3.0)   # the song and its tail

    def test_a_games_music_is_shown_where_it_is_played(self):
        game = os.path.join(self.dir, "game")
        os.mkdir(game)
        song = {"title": "Theme", "tempo": 120, "steps_per_beat": 4, "instruments": {"lead": {}},
                "patterns": {"a": {"lead": "c4:16"}}, "sequence": ["a", "a"]}
        files = {
            "music": {"theme": song, "cave": {"title": "Cave", "generate": {"mood": "dark", "seed": 7}}, "spare": song},
            "game": {"title": "Trial", "title_music": "theme", "music_sound": "rich", "music": {"generate": {"mood": "calm"}}},
            "scenes": [{"name": "Hall", "music": "theme"}, {"name": "Cave", "music": "cave", "exits": [{"to": "Hall"}]},
                       {"name": "Pit", "on_enter": [{"music": "lost"}]}, {"name": "Yard"}],
            "monsters": {"rat": {"battle_music": "cave"}, "king": {"name": "The King", "battle_music": {"generate": {"mood": "battle", "seed": 3}}}},
            "broken": None,
        }
        for name, content in files.items():
            with open(os.path.join(game, name + ".json"), "w", encoding="utf-8") as f:
                f.write("{not json" if content is None else json.dumps(content))
        found = uses(game)
        self.assertEqual({n: r["where"] for n, r in found["songs"].items()}, {
            "theme": ["game: Trial (title music)", "scenes: Hall"],
            "cave": ["monsters: rat (battle music)", "scenes: Cave"], "spare": []})
        self.assertEqual((found["songs"]["theme"]["seconds"], found["songs"]["cave"]["seconds"],
                          found["songs"]["cave"]["generated"]), (4.0, None, "dark, seed 7"))
        self.assertEqual(found["generated"], ["game: Trial - generated, calm, seed 0",
                                              "monsters: The King (battle music) - generated, battle, seed 3"])
        self.assertEqual((found["missing"], found["unused"]), ({"lost": ["scenes: Pit"]}, ["spare"]))

    def test_the_command_line(self):
        def run(*argv):
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = cli.main(["soundtrack"] + list(argv))
            return code, out.getvalue()
        folder = os.path.join(self.dir, "cl")
        self.assertEqual(run("new", folder)[0], 0)
        self.assertEqual(run("add", folder, "theme", "--tune", TUNE, "--tempo", "96", "--title", "Ode")[0], 0)
        code, text = run("make", folder, "theme", "--style", "rock", "--no-wav")
        self.assertEqual((code, text.startswith("theme/rock: 0:")), (0, True))
        self.assertEqual(run("make", folder, "theme", "quiet", "--style", "ambient", "--no-wav")[0], 0)
        self.assertEqual(run("choose", folder, "theme", "quiet")[0], 0)
        code, text = run("list", folder)
        self.assertIn("  * quiet", text)
        self.assertIn("    rock", text)
        self.assertEqual(run("check", folder), (0, "1 pieces, all in order\n"))
        game = os.path.join(self.dir, "game")
        os.mkdir(game)
        with open(os.path.join(game, "scenes.json"), "w", encoding="utf-8") as f:
            json.dump([{"name": "Hall", "music": "theme"}, {"name": "Pit", "music": "gone"}], f)
        self.assertIn("1 added, 0 replaced", run("pool", folder, "--into", game)[1])
        code, text = run("uses", game, "--check")
        self.assertEqual(code, 1)
        self.assertIn("scenes: Hall", text)
        self.assertIn("missing: 'gone' is not in music.json, but is named in scenes: Pit", text)
        self.assertEqual(run("make", folder, "nothing")[0], 1)


if __name__ == "__main__":
    unittest.main()
