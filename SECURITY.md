# Security Policy

Away Team MUD is a local, single-player terminal game. It makes no network
connections and reads no credentials. Game commands only write files when
you save (`save [slot]`, default slot `quicksave`). Saves are written under
`~/.local/share/away-team-mud/saves/` by default, or under
`$XDG_DATA_HOME/away-team-mud/saves/` if `XDG_DATA_HOME` is an absolute path.

If you find a security issue (for example in the launcher script or CI
configuration), please report it privately to Brian Ward at
brian.g.ward@gmail.com rather than opening a public issue. You should get an
acknowledgement within a few days.

Only the latest release on the `master` branch is supported.
