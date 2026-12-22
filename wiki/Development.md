# Development

## Layout

```text
src/away_team_mud/
  game.py    world, rooms, crew, command handling, demo/selftest
  cli.py     argparse entry point (--seed/--demo/--selftest/--no-colour)
  __main__.py  python -m away_team_mud
tests/       unittest suite (game logic + CLI)
scripts/launch.sh   Omarchy launcher (no install step)
manifest.json       Omarchy plugin manifest (Games)
wiki/               these pages
.github/workflows/ci.yml   tests + selftest on Python 3.10–3.13
```

## Rules of the project

- **Original content only.** Generic sci-fi homage: no copyrighted text,
  assets, character or ship names, or franchise-specific terminology.
- **Standard library only.** No third-party dependencies, ever.
- **Headless-friendly.** `--demo` and `--selftest` must always work; colour
  stays optional (`NO_COLOR` honoured, plain text when piped).
- **Deterministic.** All randomness flows from `--seed`, so sessions and
  tests are reproducible. The `Game` class takes a seed and is fully
  testable without a terminal: feed it commands with `game.handle("look")`.

## Running checks

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m away_team_mud --selftest
PYTHONPATH=src python3 -m away_team_mud --demo --seed 42
```

## Extending the game

- Add a room in `build_world()` in `game.py`, wire its exits both ways, and
  give it a `scan` line.
- Add a command in `Game.handle()`, document it in `HELP`, the README table,
  and `wiki/Playing.md`, and add a test.
- If you change the mission path, update `DEMO_SCRIPT` so `--demo` and
  `--selftest` still complete the game.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for the pull-request workflow.
