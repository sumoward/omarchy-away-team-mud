import os
import sys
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
        for word in ("look", "scan", "hail", "away", "attack",
                     "inventory", "crew", "status", "quit"):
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

    def test_take_item(self):
        game = Game()
        game.handle("go east")  # sickbay
        self.assertIn("medkit", game.handle("take medkit"))
        self.assertIn("medkit", game.handle("inventory"))
        self.assertIn("no 'medkit'", game.handle("take medkit"))

    def test_quit_ends_session(self):
        game = Game()
        game.handle("quit")
        self.assertTrue(game.over)
        self.assertIn("ended", game.handle("look"))


class TestMission(unittest.TestCase):
    def test_away_requires_transporter(self):
        self.assertIn("transporter room", Game().handle("away"))

    def test_full_mission_via_demo(self):
        self.assertTrue(selftest(seed=42))
        self.assertIn("mission accomplished", run_demo(seed=42))

    def test_attack_only_at_ruins(self):
        self.assertIn("nothing here", Game().handle("attack"))

    def test_seed_is_deterministic(self):
        self.assertEqual(run_demo(seed=7), run_demo(seed=7))


class TestColour(unittest.TestCase):
    def test_no_colour_env(self):
        with mock.patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(colour_enabled())

    def test_no_colour_flag(self):
        self.assertFalse(colour_enabled(no_colour=True))

    def test_plain_output_has_no_ansi(self):
        self.assertNotIn("\033[", run_demo(seed=42))

    def test_colour_output_has_ansi(self):
        self.assertIn("\033[", Game(colour=True).banner())


if __name__ == "__main__":
    unittest.main()
