import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from away_team_mud.game import Game, __version__, default_save_dir


def play(*commands):
    game = Game()
    for command in commands:
        game.handle(command)
    return game


class TestNames(unittest.TestCase):
    def test_single_letter_is_not_a_match(self):
        game = play("east")
        self.assertIn("no 'm'", game.handle("take m"))
        self.assertIn("not carrying 'c'", game.handle("drop c"))
        self.assertNotIn("medkit", game.inventory)

    def test_articles_prefixes_and_phrasings(self):
        game = play("east")
        self.assertIn("take the medkit", game.handle("take the med"))
        self.assertIn("Dr. Okafor", game.handle("look at the medkit"))
        self.assertIn("set down", game.handle("put down medkit"))
        self.assertIn("take the medkit", game.handle("pick up a medkit"))

    def test_npc_aliases_belong_to_their_room(self):
        game = play("east")
        self.assertIn("Only Dr. Okafor", game.handle("talk chief"))
        self.assertIn("Dr. Okafor", game.handle("talk to the doctor"))
        self.assertIn("on duty", game.handle("examine doctor"))
        self.assertIn("Dr. Okafor", game.handle("talk dr. okafor"))


class TestDialogue(unittest.TestCase):
    def test_calm_again_after_pacifying(self):
        game = play()
        game.location = "ruins"
        game.inventory.append("ration pack")
        game.handle("calm")
        self.assertIn("already happily", game.handle("calm"))

    def test_reyes_forgets_the_taken_ration_pack(self):
        game = play("west", "take ration pack")
        self.assertNotIn("ration pack", game.handle("talk reyes"))


class TestMap(unittest.TestCase):
    def assert_joined(self, text, upper, lower):
        lines = text.splitlines()
        row = next(i for i, line in enumerate(lines) if upper in line)
        label = lines[row].index(upper) + len(upper) // 2
        bar = lines[row + 1].index("|")
        self.assertLessEqual(abs(label - bar), 2, text)
        below = lines[row + 2]
        self.assertLessEqual(abs(below.index(lower) + len(lower) // 2 - bar), 2, text)

    def test_ship_connectors_stay_aligned_wherever_you_are(self):
        for location in ("bridge", "corridor", "engineering"):
            game = play()
            game.visited |= {"bridge", "corridor", "engineering"}
            game.location = location
            text = game.handle("map")
            self.assert_joined(text, "Bridge", "Corridor")
            self.assert_joined(text, "Corridor", "Engine")

    def test_planet_branch_meets_ruins(self):
        for location in ("relay", "ridge", "surface", "ruins"):
            game = play()
            game.visited |= {"relay", "ridge", "surface", "ruins"}
            game.location = location
            lines = game.handle("map").splitlines()
            plus = next(line.index("+") for line in lines if "+" in line)
            ruins = next(line for line in lines if "Ruins" in line and "down" in line)
            self.assertLessEqual(abs(ruins.index("Ruins") + 2 - plus), 2)


class TestSaves(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)

    def test_damaged_save_leaves_session_untouched(self):
        good = Game().to_dict()
        bad = [
            [], "text", None,
            {**good, "location": "lab", "health": "lots"},
            {**good, "location": "lab", "inventory": 5},
            {**good, "inventory": ["\x1b]0;owned\x07"]},
            {**good, "room_items": {"lab": [1]}},
            {**good, "visited": 3},
            {**good, "over": "false"},
            {**good, "location": "lab", "seed": "7"},
            {**good, "location": "lab", "rng_state": None},
            {**good, "rng_state": [1, 2, 3]},
            {**good, "rng_state": [-1] * 625},
            {**good, "rng_state": [2**32] * 625},
            {**good, "rng_state": [1.5] * 625},
            {**good, "rng_state": [625] * 625},
            {**good, "rng_state": [0] * 625},
            {**good, "rng_state": [2**31 - 1] + [0] * 623 + [624]},
        ]
        for data in bad:
            with self.subTest(data=data):
                (self.dir / "x.json").write_text(json.dumps(data), encoding="utf-8")
                game = Game()
                before = game.to_dict()
                self.assertIn("No valid save", game._load("x", save_dir=self.dir))
                self.assertEqual(game.to_dict(), before)

    def test_missing_fields_do_not_leak_from_the_active_session(self):
        game = play("east", "take medkit")
        game.beacon_recovered = True
        game.health = 5
        game.load_dict({"location": "surface"})
        fresh = Game()
        self.assertFalse(game.beacon_recovered)
        self.assertEqual(game.health, fresh.health)
        self.assertEqual(game.to_dict()["room_items"], fresh.to_dict()["room_items"])
        game.load_dict({"inventory": ["beacon core"]})
        self.assertTrue(game.beacon_recovered)

    def test_loaded_game_continues_the_random_sequence(self):
        game = Game(seed=7)
        game.location = "ruins"
        game.handle("attack")
        game._save("x", save_dir=self.dir)
        expected = game.handle("attack")
        for other in (Game(seed=7), Game(seed=99), game):
            with self.subTest(seed=other.seed):
                other._load("x", save_dir=self.dir)
                self.assertEqual(other.handle("attack"), expected)
                self.assertEqual(other.seed, 7)

    def test_save_without_rng_state_restarts_from_its_seed(self):
        old = play("south").to_dict()
        old.pop("rng_state", None)
        old.update(seed=7, location="ruins")
        (self.dir / "x.json").write_text(json.dumps(old), encoding="utf-8")
        game = Game(seed=99)
        game.rng.random()
        self.assertIn("Loaded", game._load("x", save_dir=self.dir))
        reference = Game(seed=7)
        reference.location = "ruins"
        self.assertEqual(game.handle("attack"), reference.handle("attack"))

    def test_save_without_seed_uses_the_default_seed(self):
        game = Game(seed=99)
        game.load_dict({"location": "ruins"})
        reference = Game()
        reference.location = "ruins"
        self.assertEqual(game.seed, reference.seed)
        self.assertEqual(game.handle("attack"), reference.handle("attack"))

    def test_bad_slot_names_are_refused(self):
        for slot in ("../x", "!!!", "a b", ""):
            with self.subTest(slot=slot):
                self.assertIn("Slot names", Game()._save(slot, save_dir=self.dir))
                self.assertIn("Slot names", Game()._load(slot, save_dir=self.dir))
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_slots_accepted_by_earlier_releases_still_load(self):
        for slot in ("méridian", "slot²", "x" * 40):
            with self.subTest(slot=slot):
                self.assertIn("saved", play("south")._save(slot, save_dir=self.dir))
                self.assertIn("Loaded", Game()._load(slot, save_dir=self.dir))

    def test_oversized_slot_name_reports_failure(self):
        self.assertIn("Could not save", Game()._save("x" * 300, save_dir=self.dir))
        self.assertIn("No valid save", Game()._load("x" * 300, save_dir=self.dir))
        self.assertEqual(list(self.dir.iterdir()), [])

    def test_failed_save_keeps_previous_file(self):
        Game()._save("x", save_dir=self.dir)
        before = (self.dir / "x.json").read_text(encoding="utf-8")
        with mock.patch("os.replace", side_effect=OSError("disk full")):
            self.assertIn("Could not save", play("south")._save("x", save_dir=self.dir))
        self.assertEqual((self.dir / "x.json").read_text(encoding="utf-8"), before)
        self.assertEqual([p.name for p in self.dir.iterdir()], ["x.json"])

    def test_relative_xdg_data_home_is_ignored(self):
        with mock.patch.dict(os.environ, {"XDG_DATA_HOME": "relative"}):
            self.assertTrue(default_save_dir().is_absolute())


class TestPackaging(unittest.TestCase):
    def test_versions_agree(self):
        manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
        pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertEqual(manifest["version"], __version__)
        self.assertIn(f'version = "{__version__}"', pyproject)
        for entry in manifest["entryPoints"].values():
            self.assertTrue((ROOT / entry).is_file())


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "needs bash")
class TestLauncher(unittest.TestCase):
    def test_new_terminal_survives_awkward_paths_and_arguments(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "o'brien's $HOME dir"
            for part in ("src", "scripts"):
                shutil.copytree(ROOT / part, repo / part)
            terminal = Path(tmp) / "faketerm"
            terminal.write_text('#!/bin/bash\nshift\nunset PYTHONPATH\nexec "$@"\n', encoding="utf-8")
            terminal.chmod(0o755)
            result = subprocess.run(
                [str(repo / "scripts" / "launch.sh"), "--seed", "7"],
                env={**os.environ, "TERMINAL": str(terminal), "PYTHON_BIN": sys.executable},
                input="", capture_output=True, text=True, timeout=30, cwd=tmp)
        self.assertIn("(seed 7)", result.stdout, result.stderr)

    def launch_with(self, *terminals):
        with tempfile.TemporaryDirectory() as tmp:
            for tool in ("bash", "dirname", "readlink"):
                (Path(tmp) / tool).symlink_to(shutil.which(tool))
            for name in terminals:
                path = Path(tmp) / name
                path.write_text(f"#!/bin/bash\necho used-{name}\n", encoding="utf-8")
                path.chmod(0o755)
            env = {k: v for k, v in os.environ.items() if k != "TERMINAL"}
            env["PATH"] = tmp
            return subprocess.run(
                [str(ROOT / "scripts" / "launch.sh")], env=env,
                input="", capture_output=True, text=True, timeout=30).stdout.strip()

    def test_installed_terminal_is_preferred_to_xdg_terminal_exec(self):
        self.assertEqual(self.launch_with("xdg-terminal-exec", "xterm"), "used-xterm")

    def test_xdg_terminal_exec_is_the_last_resort(self):
        self.assertEqual(self.launch_with("xdg-terminal-exec"), "used-xdg-terminal-exec")


if __name__ == "__main__":
    unittest.main()
