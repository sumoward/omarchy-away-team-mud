# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and the project aims to follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- `look at <thing>` and `put down <item>`; articles (`take the medkit`) are ignored.

### Changed

- The bar widget uses Omarchy's `BarWidget`/`WidgetButton`, so it follows the
  theme, fits vertical bars, has a tooltip, and finds its own launcher.

### Fixed

- Loading a save restores its seed and random number generator state, so play
  continues exactly as it would have from the moment of saving. Older saves
  still load; their random sequence restarts from the saved seed.
- A damaged or hand-edited save no longer crashes the game or half-loads.
  Missing fields use new-game defaults instead of keeping current progress.
- Saving is atomic; invalid slot names are refused instead of being rewritten
  (`save !!!` used to overwrite the quicksave). Previously valid slot names
  still work.
- Items match whole words or prefixes of at least three letters, so `drop c`
  no longer drops the communicator. Crew names use aliases specific to the
  room's crew member, so `talk chief` in Sickbay no longer reaches the doctor.
- `map` connectors stay aligned wherever you are.
- `calm` after befriending the creature, and Lt. Reyes' ration pack hint.
- The launcher handles paths containing quotes and checks `xdg-terminal-exec`
  last when looking for a terminal after the optional `TERMINAL` override.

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
