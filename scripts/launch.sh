#!/usr/bin/env bash
# Away Team MUD launcher for Omarchy.
# Runs in place if already in a terminal; otherwise opens an available terminal.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

PYTHON_BIN="${PYTHON_BIN:-python3}"
export PYTHONPATH="${REPO_ROOT}/src${PYTHONPATH:+:${PYTHONPATH}}"

if [ -t 0 ] && [ -t 1 ]; then
    exec "${PYTHON_BIN}" -m away_team_mud "$@"
fi

# Headless modes need no terminal emulator.
for arg in "$@"; do
    case "$arg" in
        --demo|--selftest|-h|--help|--version)
            exec "${PYTHON_BIN}" -m away_team_mud "$@"
            ;;
    esac
done

# Paths and arguments go through as positional parameters, never as shell source.
# PYTHONPATH is passed too: server-based terminals do not inherit this environment.
# shellcheck disable=SC2016
run='export PYTHONPATH="$1"; shift; "$0" -m away_team_mud "$@"; echo; read -r -p "Press Enter to close…" _'
cmd=(bash -c "$run" "${PYTHON_BIN}" "${PYTHONPATH}" "$@")

for term in "${TERMINAL:-}" xdg-terminal-exec alacritty ghostty kitty foot wezterm konsole gnome-terminal xterm; do
    [ -n "$term" ] || continue
    if command -v "$term" >/dev/null 2>&1; then
        # It can be installed with no terminal registered, so probe it first.
        if [ "${term##*/}" = xdg-terminal-exec ] && ! "$term" --print-id >/dev/null 2>&1; then
            continue
        fi
        case "${term##*/}" in
            gnome-terminal) exec "$term" -- "${cmd[@]}" ;;
            wezterm) exec "$term" start -- "${cmd[@]}" ;;
            *) exec "$term" -e "${cmd[@]}" ;;
        esac
    fi
done

echo "away-team-mud: no terminal emulator found; run:" >&2
echo "  PYTHONPATH=\"${REPO_ROOT}/src\" ${PYTHON_BIN} -m away_team_mud" >&2
exit 1
