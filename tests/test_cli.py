import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from away_team_mud.cli import main


def run_cli(argv):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(argv)
    return code, buffer.getvalue()


class TestCli(unittest.TestCase):
    def test_demo_exits_zero(self):
        code, out = run_cli(["--demo", "--seed", "42"])
        self.assertEqual(code, 0)
        self.assertIn("AWAY TEAM MUD", out)
        self.assertIn("demo complete", out)

    def test_selftest_passes(self):
        code, out = run_cli(["--selftest"])
        self.assertEqual(code, 0)
        self.assertIn("SELFTEST: PASS", out)


if __name__ == "__main__":
    unittest.main()
