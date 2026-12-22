# Playing Away Team MUD

## The mission

Your ship is in orbit over a temperate, rust-red planet. A faint artificial
signal is coming from near the landing site. Investigate it, recover what
you find, and beam back safely.

## The ship and the planet

- **Bridge** — command deck and viewscreen (east: sickbay, south: corridor)
- **Corridor** — connects bridge, engineering, and the transporter room
- **Sickbay** — the doctor, and a medkit worth taking
- **Engineering** — the engine core, the chief, and a spanner
- **Transporter Room** — use `away` here to beam down
- **Planet Surface** — landing site; east to the ruins, north to the ridge
- **Rocky Ridge** — a view over the dry riverbed
- **Ruined Outpost** — the chiming beacon, its core, and one shaggy,
  six-legged local who objects to visitors

## Commands

| Command | Effect |
| --- | --- |
| `look` / `l` | Describe the current room, items, and exits |
| `go n/s/e/w`, or `n`, `south`, … | Move (up/down also work where exits exist) |
| `scan` | Hand-scanner reading for the current area |
| `hail` | Open a comm channel; who answers depends on where you are |
| `away` | Beam down from the transporter room; beam back from the surface |
| `attack` | Discourage the creature in the ruins (it nips back) |
| `take <item>` | Pick up a visible item, e.g. `take beacon core` |
| `inventory` / `i` | List what you are carrying |
| `crew` | Away team roster |
| `status` | Health, location, turns, mission progress |
| `help` / `?` | Command list |
| `quit` / `q` | End the session |

## Options

- `--seed N` — reproducible randomness (combat rolls); default 42.
- `--demo` — play a complete scripted session headlessly and exit.
- `--selftest` — same script, but verify the mission completes (exit 0/1).
- `--no-colour` — no ANSI colour; `NO_COLOR=1` in the environment does the
  same. Colour is never used when output is piped.

## Tips

- `scan` and `hail` give different answers in different places — try them on
  the bridge and on the surface.
- The creature can be discouraged in a few `attack`s; watch your health in
  `status`.
- The mission ends when you beam back carrying the beacon core.
