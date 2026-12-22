# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
aims to follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-22

### Added

- Original generic sci-fi text adventure: bridge, corridor, sickbay,
  engineering, transporter room, and a three-room planet surface.
- Commands: `look`, `go n/s/e/w`, `scan`, `hail`, `away`, `attack`,
  `take`, `inventory`, `crew`, `status`, `help`, `quit`.
- A complete mission: investigate the beacon signal, deal with the local
  wildlife, recover the beacon core, and beam back.
- Optional ANSI colour (terminal-only, `NO_COLOR` / `--no-colour` honoured).
- `--seed` for reproducible sessions, `--demo` headless scripted session,
  and `--selftest` verification mode.
- Omarchy plugin manifest (`io.github.sumoward.away-team-mud`) and launcher.
- `unittest` suite and GitHub Actions CI.
