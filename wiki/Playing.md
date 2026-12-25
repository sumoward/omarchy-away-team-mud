# Playing Away Team MUD

## The mission

Your ship is in orbit over a temperate, rust-red planet. A faint artificial
signal is coming from a ruined outpost near the landing site. Explore your
ship, gather supplies, beam down with your away team, investigate the planet
and its sunken vault, and beam back safely with the **beacon core**.

## The ship and the planet (14 rooms)

### Starship decks
- **Bridge** — command deck and viewscreen (`west` Science Lab, `east` Sickbay, `south` Corridor)
- **Science Lab** — Lieutenant Reyes (analyzes your mineral sample & star chart) and a `ration pack`
- **Sickbay** — Dr. Okafor (heals you to 100 HP when you `talk doctor`) and a `medkit`
- **Corridor** — connects Bridge, Crew Mess, Engineering, and Transporter Room
- **Crew Mess** — warm lamps and a `thermos of tea` (restores up to 15 HP)
- **Engineering** — Chief Lindqvist and her favourite `spanner`
- **Transporter Room** — Ensign Park; type `away` here to beam down

### Planet surface & underground
- **Planet Surface** — standing stones and a `sample case` (`north` Ridge, `east` Ruins, `south` Dry Riverbed)
- **Rocky Ridge** — overlooks the riverbed (`north` Canyon Relay Dish, `east` Ruins, `south` Surface)
- **Canyon Relay Dish** — jammed parabolic dish that you can repair with `use spanner`
- **Dry Riverbed** — glittering crystal veins where `use sample case` collects a `mineral sample` (`east` Tidal Cave)
- **Tidal Cave** — glowing turquoise moss and an ancient `power cell`
- **Ruined Outpost** — the chiming `beacon core`, steps `down` to the vault, and a shaggy six-legged creature
- **Sunken Vault** — dormant holographic star-chart archive (awaken with `use power cell`) and an `ancient star chart`

## Commands

| Command | Effect |
| --- | --- |
| `look` / `l`, `look at <thing>` | Describe the current room, items, and exits, or inspect something |
| `go n/s/e/w/u/d`, or `n`, `down`, … | Move |
| `examine <thing>` / `x <thing>` | Inspect an item, crew member, creature, or equipment |
| `take <item>` / `drop <item>` (`put down <item>`) | Pick up or set down an item |
| `use <item>` | Use medkit, tea, spanner, sample case, ration pack, or power cell |
| `talk [person]` | Speak with a crew member in the room |
| `scan` / `hail` | Scan the current area or open a comm channel |
| `away` | Beam down from the transporter room; beam back from anywhere planetside except the vault |
| `attack` | Discourage the creature in the ruins (it nips back) |
| `calm` | Offer a `ration pack` to peacefully befriend the creature |
| `map` / `m` | Show ASCII map of the starship deck or planet surface |
| `log` / `journal` | Track primary & optional objectives and Captain's score |
| `inventory` / `i`, `crew`, `status` | Gear, roster, health, score, and mission progress |
| `save [slot]` / `load [slot]` | Save and resume progress offline (default slot: `quicksave`; slot names: letters, numbers, `-`, `_`) |
| `help` / `?`, `quit` / `q` | Command list / end session |

Item names match whole words or prefixes of at least three letters. Articles
are ignored, so `take the med` works for the medkit.

Saves go in `~/.local/share/away-team-mud/saves/` by default. If
`XDG_DATA_HOME` is set to an absolute path, saves go in
`$XDG_DATA_HOME/away-team-mud/saves/` instead.

A save keeps the seed and the random number generator state, so a loaded game
continues exactly as it would have from the moment you saved. Saves made before
this was recorded still load; their random sequence restarts from the saved
seed.

## Tips for a Legendary Explorer rating

- Visit the **Science Lab** (`west` of Bridge) and **Engineering** before beaming down to grab the `ration pack` and `spanner`.
- Use `calm` at the **Ruined Outpost** with the `ration pack` for a peaceful resolution and bonus points.
- Collect the `mineral sample` at the **Dry Riverbed**, power the **Sunken Vault** with the `power cell` from the **Tidal Cave**, and repair the **Canyon Relay Dish**.
- Beam back without the `beacon core` so Lt. Reyes can analyze your sample in the **Science Lab**. Then beam down again to retrieve the core: returning to the ship with it ends the mission immediately.
