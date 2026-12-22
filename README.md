# Away Team MUD

[![CI](https://github.com/sumoward/omarchy-away-team-mud/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/omarchy-away-team-mud/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](pyproject.toml)
[![Dependencies: none](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](pyproject.toml)
[![Omarchy plugin](https://img.shields.io/badge/Omarchy-Games-purple.svg)](manifest.json)

A small, original science-fiction text adventure for the terminal. You are
the captain of a starship in orbit over a rust-red planet. Something down
there is still transmitting. Assemble your away team, beam down, investigate
the ruins, deal with the local wildlife, and bring the beacon core home.

```text
        ___
   ____/   \____        AWAY TEAM MUD
  <  o o o o o  >       an original text adventure
   \___________/        of starships and strange planets
        |   |
       /_____\
```

## Quick start

No dependencies — Python 3.10+ standard library only.

```sh
git clone https://github.com/sumoward/omarchy-away-team-mud.git
cd omarchy-away-team-mud
./scripts/launch.sh
```

Or install it properly:

```sh
pip install .
away-team-mud
```

Or run it straight from the source tree:

```sh
PYTHONPATH=src python3 -m away_team_mud
```

## How it plays

```text
AWAY TEAM MUD  (seed 42)
An original text adventure of starships and strange planets.
Type 'help' for commands.

Bridge
A quiet command deck. A wide viewscreen shows a rust-red planet turning
slowly below. Consoles murmur; the captain's chair is empty because the
captain is, for once, you.
Exits: east, south.

> scan
Long-range scan: one temperate planet, breathable air, faint artificial
signals near the landing site.

> go south
Corridor
...
> go east
Transporter Room
...
> away
The world dissolves into light and reassembles as red dust and weak-tea sky.

Planet Surface
Red dust, low scrub, and a sky the colour of weak tea. ...
```

Explore the bridge, sickbay, engineering, and the transporter room, then
beam down to the planet surface, the rocky ridge, and the ruined outpost.

### Commands

| Command | What it does |
| --- | --- |
| `look` (`l`) | Describe where you are |
| `go n/s/e/w` (or just `n`, `south`, …) | Move |
| `scan` | Scan the area with your hand scanner |
| `hail` | Open a comm channel |
| `away` | Beam to the planet surface / beam back (transporter room) |
| `attack` | Discourage a hostile creature |
| `take <item>` | Pick up an item |
| `inventory` (`i`) | What you are carrying |
| `crew` | Away team roster |
| `status` | Health, location, mission progress |
| `help` (`?`) | Command list |
| `quit` (`q`) | End the session |

### Options

```text
--seed N       reproducible session (default 42)
--demo         headless scripted session, then exit
--selftest     scripted session + verify the mission completes
--no-colour    disable ANSI colour (NO_COLOR is also honoured)
--version      print version
```

Colour is only used on interactive terminals; piped output is always plain
text. See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Omarchy

This repo is an Omarchy plugin (`manifest.json`, category **Games**, id
`io.github.sumoward.away-team-mud`). The launcher is `scripts/launch.sh`,
which runs the game in the current terminal with no install step.

## Development

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m away_team_mud --selftest
```

See [CONTRIBUTING.md](CONTRIBUTING.md), the [wiki](wiki/Home.md), and
[CHANGELOG.md](CHANGELOG.md).

## Disclaimer

Away Team MUD is an unofficial, original homage to classic science-fiction
television and text adventures. It is not affiliated with, endorsed by, or
connected to any television franchise, studio, or rights holder. It contains
no copyrighted text, assets, character or ship names, or franchise-specific
terminology — every name, place, and line of prose here was written for this
project, using only generic science-fiction ideas.

## Licence

[MIT](LICENSE) © 2026 Brian Ward.
