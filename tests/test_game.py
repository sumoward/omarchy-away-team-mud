import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from away_team_mud.game import Game, colour_enabled, run_demo, selftest


class TestMovement(unittest.TestCase):
    def test_starts_on_bridge(self):
        self.assertIn("Bridge", Game().handle("look"))

    def test_go_and_shortcuts(self):
        game = Game()
        self.assertIn("Corridor", game.handle("go south"))
        self.assertIn("Engineering", game.handle("s"))
        self.assertIn("Corridor", game.handle("north"))

    def test_blocked_direction(self):
        self.assertIn("cannot go north", Game().handle("go north"))

    def test_unknown_command(self):
        self.assertIn("Unknown command", Game().handle("dance"))


class TestCommands(unittest.TestCase):
    def test_help_lists_core_commands(self):
        help_text = Game().handle("help")
        for word in ("look", "scan", "hail", "away", "attack", "calm",
                     "examine", "use", "talk", "drop", "map", "log",
                     "save", "load", "inventory", "crew", "status", "quit"):
            self.assertIn(word, help_text)

    def test_crew_inventory_status(self):
        game = Game()
        self.assertIn("Dr. Okafor", game.handle("crew"))
        self.assertIn("hand scanner", game.handle("inventory"))
        status = game.handle("status")
        self.assertIn("Health: 100/100", status)
        self.assertIn("Bridge", status)

    def test_scan_and_hail(self):
        game = Game()
        self.assertIn("temperate planet", game.handle("scan"))
        self.assertIn("beacon", game.handle("hail"))

    def test_take_drop_and_examine_item(self):
        game = Game()
        game.handle("go east")  # sickbay
        self.assertIn("medkit", game.handle("take medkit"))
        self.assertIn("medkit", game.handle("inventory"))
        self.assertIn("no 'medkit'", game.handle("take medkit"))
        self.assertIn("Dr. Okafor", game.handle("examine medkit"))
        self.assertIn("set down", game.handle("drop medkit"))
        self.assertNotIn("medkit", game.inventory)

    def test_use_medkit_and_talk_to_doctor(self):
        game = Game()
        game.handle("go east")  # sickbay
        game.handle("take medkit")
        game.health = 50
        self.assertIn("+40 health", game.handle("use medkit"))
        self.assertEqual(game.health, 90)
        self.assertIn("+10 health", game.handle("talk doctor"))
        self.assertEqual(game.health, 100)

    def test_quit_ends_session(self):
        game = Game()
        game.handle("quit")
        self.assertTrue(game.over)
        self.assertIn("ended", game.handle("look"))

    def test_map_and_log(self):
        game = Game()
        self.assertIn("Starship Deck Plan", game.handle("map"))
        self.assertIn("Captain's Mission Log", game.handle("log"))


class TestPuzzlesAndMission(unittest.TestCase):
    def test_away_requires_transporter(self):
        self.assertIn("transporter room", Game().handle("away"))

    def test_full_mission_via_demo(self):
        self.assertTrue(selftest(seed=42))
        self.assertIn("mission accomplished", run_demo(seed=42))

    def test_attack_only_at_ruins(self):
        self.assertIn("nothing here", Game().handle("attack"))

    def test_peaceful_creature_resolution_and_side_quests(self):
        game = Game(seed=42)
        game.handle("west")                 # Science Lab
        game.handle("take ration pack")
        game.handle("east")                 # Bridge
        game.handle("south")                # Corridor
        game.handle("south")                # Engineering
        game.handle("take spanner")
        game.handle("north")                # Corridor
        game.handle("east")                 # Transporter
        game.handle("away")                 # Planet Surface
        game.handle("take sample case")
        game.handle("south")                # Dry Riverbed
        self.assertIn("mineral sample", game.handle("use sample case"))
        game.handle("east")                 # Tidal Cave
        game.handle("take power cell")
        game.handle("west")                 # Dry Riverbed
        game.handle("north")                # Planet Surface
        game.handle("north")                # Rocky Ridge
        game.handle("north")                # Canyon Relay Dish
        self.assertIn("alignment", game.handle("use spanner"))
        self.assertTrue(game.relay_repaired)
        game.handle("south")                # Rocky Ridge
        game.handle("east")                 # Ruined Outpost
        self.assertIn("Peaceful diplomacy", game.handle("calm"))
        self.assertTrue(game.creature_pacified)
        game.handle("down")                 # Sunken Vault
        self.assertIn("constellations", game.handle("use power cell"))
        self.assertTrue(game.vault_powered)
        game.handle("take star chart")
        self.assertIn("solid rock", game.handle("away"))
        game.handle("up")                   # Ruined Outpost
        game.handle("take beacon core")
        out = game.handle("away")
        self.assertTrue(game.won)
        self.assertIn("Legendary Explorer", out)

    def test_save_and_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            save_dir = Path(tmp)
            g1 = Game(seed=7)
            g1.handle("south")
            g1.handle("south")
            g1.handle("take spanner")
            msg = g1._save("slot1", save_dir=save_dir)
            self.assertIn("saved", msg)

            g2 = Game(seed=7)
            loaded = g2._load("slot1", save_dir=save_dir)
            self.assertIn("Engineering", loaded)
            self.assertEqual(g2.location, "engineering")
            self.assertIn("spanner", g2.inventory)

    def test_seed_is_deterministic(self):
        self.assertEqual(run_demo(seed=7), run_demo(seed=7))


class TestColour(unittest.TestCase):
    def test_no_colour_env(self):
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(colour_enabled())

    def test_dumb_term(self):
        env = {k: v for k, v in os.environ.items() if k.upper() != "NO_COLOR"}
        env["TERM"] = "dumb"
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertFalse(colour_enabled())

    def test_no_colour_flag(self):
        self.assertFalse(colour_enabled(no_colour=True))

    def test_plain_output_has_no_ansi(self):
        self.assertNotIn("\033[", run_demo(seed=42))

    def test_colour_output_has_ansi(self):
        self.assertIn("\033[", Game(colour=True).banner())


if __name__ == "__main__":
    unittest.main()
