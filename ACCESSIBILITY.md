# Accessibility

Away Team MUD is a text-first game designed to work well with assistive
technology and plain terminals.

- **Screen readers:** all game state is plain text; nothing is conveyed by
  colour or timing alone. There are no timed inputs.
- **Map:** `map` is an ASCII drawing that relies on position. `look` always
  lists the exits in words, so the map is never required.
- **Colour:** ANSI colour is used only on interactive terminals and is fully
  disabled by setting `NO_COLOR` or `TERM=dumb`, or by passing
  `--no-colour` (`--no-color`). Piped or redirected output is always plain text.
- **Keyboard only:** the whole game is typed commands (`help` lists them);
  no mouse is needed.
- **Headless / scripted play:** `--demo` prints a complete scripted session
  and `--selftest` verifies it, which also makes the game easy to drive from
  other tools.
- **Deterministic:** `--seed N` makes sessions reproducible, so a confusing
  moment can be replayed exactly.

Found an accessibility barrier? Please open an issue — it counts as a bug.
