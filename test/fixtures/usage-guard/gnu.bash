# shellcheck shell=bash
# Sourced by the copy of the guard's suite that suite.sh makes, on a Mac: what the suite's own lines need of bash 4 and
# the GNU tools. Functions, not programs in PATH: the guard and the status line under test get Apple's own tools.

GNU_PY="$(dirname "${BASH_SOURCE[0]}")/gnu.py"

# The test's stand-in clock is a zone folder in TZDIR, which Apple's C library does not read: it takes the file's path
date() {
  local TZ="${TZ-}"
  [ -z "${TZDIR:-}" ] || [ "$TZ" != America/New_York ] || TZ=":$TZDIR/$TZ"
  [ -n "$TZ" ] || unset TZ
  case " $* " in *' -d '* | *%N*) python3 "$GNU_PY" date "$@" ;; *) command date "$@" ;; esac
}
touch() { if [ "${1:-}" = -d ]; then python3 "$GNU_PY" touch "$@"; else command touch "$@"; fi; }
ls() { if [ "${2:-}" = --time-style=+%s ]; then stat -f '%Sp %l %Su %Sg %z %m %N' "$3"; else command ls "$@"; fi; }
# GNU's \s and \x1b, and an -i without a suffix
sed() {
  local word args=()
  for word in "$@"; do
    word="${word//\\s/[[:space:]]}"
    args+=("${word//\\x1b/$'\033'}")
    [ "$word" != -i ] || args+=("")
  done
  command sed "${args[@]}"
}
wc() { command wc "$@" | tr -d ' '; }

# mapfile -t <array>
mapfile() {
  local line at=0
  # shellcheck disable=SC2034  # the eval reads it
  while IFS= read -r line; do
    eval "$2[$at]=\$line"
    at=$((at + 1))
  done
}
