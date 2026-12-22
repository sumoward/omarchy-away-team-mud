"""Command-line entry point for Away Team MUD."""

from __future__ import annotations

import argparse
import sys

try:
    import readline  # noqa: F401 - enables interactive command history on Unix
except ImportError:
    pass

from .game import Game, colour_enabled, run_demo, selftest, __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="away-team-mud",
        description="Away Team MUD: an original generic sci-fi text "
                    "adventure. Explore a 14-room starship & planet, talk to "
                    "your crew, solve puzzles, and recover the beacon core.")
    parser.add_argument("--seed", type=int, default=42,
                        help="random seed for reproducible sessions "
                             "(default: 42)")
    parser.add_argument("--demo", action="store_true",
                        help="run a headless scripted session and exit")
    parser.add_argument("--selftest", action="store_true",
                        help="run the scripted session and verify the "
                             "mission completes; exit 0 on success")
    parser.add_argument("--no-colour", "--no-color", action="store_true",
                        dest="no_colour",
                        help="disable ANSI colour (NO_COLOR is also honoured)")
    parser.add_argument("--version", action="version",
                        version=f"away-team-mud {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.selftest:
        ok = selftest(seed=args.seed)
        print(run_demo(seed=args.seed))
        print("SELFTEST:", "PASS" if ok else "FAIL")
        return 0 if ok else 1
    if args.demo:
        print(run_demo(seed=args.seed))
        return 0

    game = Game(seed=args.seed,
                colour=colour_enabled(no_colour=args.no_colour))
    print(game.banner())
    while not game.over:
        try:
            line = input("\n> ")
        except (EOFError, KeyboardInterrupt):
            print("\nYou sign off. The ship sails on without you, briefly.")
            return 0
        print(game.handle(line))
    return 0


if __name__ == "__main__":
    sys.exit(main())
