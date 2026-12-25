# Development

## Layout

```text
src/away_team_mud/
  game.py      14-room world, crew dialogue, item/puzzle engine, ASCII map, save/load, demo/selftest
  cli.py       argparse entry point (--seed/--demo/--selftest/--no-colour) + readline history
  __main__.py  python -m away_team_mud
tests/         unittest suite (movement, puzzles, peaceful ending, map, save/load, CLI, launcher)
scripts/launch.sh  executable Omarchy launcher (auto-opens terminal when no TTY)
BarWidget.qml      Omarchy bar widget (extends qs.Ui BarWidget)
manifest.json      Omarchy plugin manifest (io.github.sumoward.away-team-mud, Games)
wiki/              these pages
.github/workflows/ci.yml   tests + selftest on Python 3.10–3.13
```

## Rules of the project

- **Original content only.** Generic sci-fi homage: no copyrighted text,
  assets, character or ship names, or franchise-specific terminology.
- **Standard library only.** No third-party dependencies, ever.
- **Headless-friendly.** `--demo` and `--selftest` must always work; colour
  stays optional (`NO_COLOR`, `TERM=dumb`, and piped output honoured).
- **Deterministic.** All randomness flows from `--seed`, and `Game` stays
  I/O-free for direct `game.handle(...)` testing.

## Running checks

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m away_team_mud --selftest
PYTHONPATH=src python3 -m away_team_mud --demo --seed 42
```
