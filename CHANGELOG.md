# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project aims to follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.2.0] - 2026-12-22

### Fixed

- Fixed `colour_enabled` to honour `TERM=dumb`.
- Updated `scripts/launch.sh` to automatically open an available terminal
  emulator when launched from an Omarchy menu/bar without a TTY.
- Added missing `.github/workflows/ci.yml` referenced by the README CI badge.

### Added

- Expanded world from 8 to 14 interconnected rooms: Science Lab, Crew Mess,
  Canyon Relay Dish, Dry Riverbed, Tidal Cave, and Sunken Vault.
- Classic text-adventure verbs: `examine` (`x`), `use`, `talk`, `drop`,
  `calm` (peaceful diplomacy alternative to combat!), `map` (`m`), `log`,
  and local offline `save` / `load` slots.
- Interactive puzzles & optional science objectives: heal with `medkit`/Dr. Okafor,
  repair the Canyon Relay Dish with the `spanner`, collect and analyze a
  `mineral sample`, power the Sunken Vault archive with the `power cell`, and
  earn a Captain's Rating & Score.
- Added Omarchy `BarWidget.qml` and `readline` command history support.

## [0.1.0] - 2026-12-22

### Added

- Original generic sci-fi text adventure with 8 rooms, core verbs, ANSI colour,
  `--seed`, `--demo`, `--selftest`, and Omarchy plugin manifest.
