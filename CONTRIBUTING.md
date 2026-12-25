# Contributing

Thanks for your interest in Away Team MUD.

## Ground rules

- This is an original, generic science-fiction homage. Do not add copyrighted
  text, assets, character or ship names, or franchise-specific terminology
  from any existing series. Invented names and generic sci-fi terms only.
- Python standard library only — no third-party dependencies.
- Keep the game playable headlessly: `--demo` and `--selftest` must keep
  working, and colour must stay optional (`NO_COLOR` honoured).

## Workflow

1. Fork and branch from `master`.
2. Make your change, with tests (`tests/`, `unittest` style).
3. Run the checks:

   ```sh
   PYTHONPATH=src python3 -m unittest discover -s tests -v
   PYTHONPATH=src python3 -m away_team_mud --selftest
   ```

4. Open a pull request describing what changed and how you tested it.

Small, focused pull requests are easiest to review. Bug reports and feature
ideas are welcome via the issue templates.
