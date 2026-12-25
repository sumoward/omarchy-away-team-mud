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

Or install the command (Arch and Omarchy refuse a system-wide `pip install`,
so use `pipx`, or `pip` inside a virtual environment):

```sh
pipx install .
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
Type 'help' for commands, 'map' for deck/surface plan, 'log' for objectives.

Bridge
A quiet command deck. A wide viewscreen shows a rust-red planet turning
slowly below. Consoles murmur; the captain's chair is empty because the
captain is, for once, you.
Exits: east, south, west.

> scan
Long-range scan: one temperate planet, breathable air, faint artificial
signals near the landing site and a damaged relay dish on a northern canyon
rim.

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

Explore a 14-room starship and planet — Bridge, Science Lab, Corridor, Crew
Mess, Sickbay, Engineering, Transporter Room, Planet Surface, Rocky Ridge, Canyon
Relay Dish, Dry Riverbed, Tidal Cave, Ruined Outpost, and the Sunken Vault —
talk to your crew, repair the relay, collect mineral samples, awaken the
ancient archive, resolve the wildlife encounter by wits or rations, and bring
the beacon core home.

### Commands

| Command | What it does |
| --- | --- |
| `look` (`l`), `look at <thing>` | Describe where you are, or inspect something |
| `go n/s/e/w/u/d` (or `n`, `down`, …) | Move |
| `examine <thing>` (`x`) | Inspect items, crew, creatures, or equipment |
| `take <item>` / `drop <item>` (`put down <item>`) | Pick up or set down an item |
| `use <item>` | Use medkit, spanner, sample case, ration pack, tea, or power cell |
| `talk [person]` | Speak with crew members (Dr. Okafor heals you in Sickbay!) |
| `scan` / `hail` | Scan the area or open a comm channel |
| `away` | Beam down from the Transporter Room / beam back from the planet (not the vault) |
| `attack` / `calm` | Discourage wildlife or peacefully befriend it with a ration pack |
| `map` (`m`) | Show an ASCII deck plan or planetary surface map |
| `log` (`journal`) | Track primary + optional objectives and Captain's score |
| `inventory` (`i`), `crew`, `status` | Gear, roster, health, and progress |
| `save [slot]` / `load [slot]` | Save and resume offline locally (default slot: `quicksave`) |
| `help` (`?`), `quit` (`q`) | Command list / end session |

Item names match whole words or prefixes of at least three letters. Articles
are ignored, so `take the med` works for the medkit.

### Options

```text
--seed N       reproducible session (default 42)
--demo         headless scripted session, then exit
--selftest     scripted session + verify the mission completes
--no-colour, --no-color
               disable ANSI colour
--version      print version
```

Colour is only used on interactive terminals and is disabled when `NO_COLOR`
is set or `TERM=dumb`. See [ACCESSIBILITY.md](ACCESSIBILITY.md).

## Omarchy

This repo is an Omarchy plugin (`manifest.json`, category **Games**, id
`io.github.sumoward.away-team-mud`). The launcher is `scripts/launch.sh`,
which runs the game with no install step. It uses the current terminal when
run there. The **Away Team** bar widget (**AT** on vertical bars) needs an
available terminal emulator for interactive play.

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


## Install and remove

```sh
omarchy plugin add https://github.com/sumoward/omarchy-away-team-mud.git --enable
omarchy plugin remove io.github.sumoward.away-team-mud
```

Removing the plugin keeps your saves. To remove them too, delete
`~/.local/share/away-team-mud/saves/`, or `$XDG_DATA_HOME/away-team-mud/saves/`
if `XDG_DATA_HOME` is set to an absolute path.
