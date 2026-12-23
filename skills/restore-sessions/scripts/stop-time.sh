#!/usr/bin/env bash
# usage: stop-time.sh [time]
# Prints three lines from `journalctl --list-boots` or, on a Mac, from macOS's record of restarts (mac_boots.py); times
# are local = ET:
#   stop<TAB><end time of boot -1>      e.g. "stop	Thu 2026-10-15 04:56:11 EDT"   (the WSL/Windows stop)
#   boot<TAB><start time of boot 0>     e.g. "boot	Thu 2026-10-15 06:13:05 EDT"   (this boot)
#   prev<TAB><start time of boot -1>    e.g. "prev	Wed 2026-10-14 23:40:46 EDT"   (the boot that was stopped)
# Exit 1 with "no stop time: <reason>" when neither is there or boot -1 has no end time.
#   stop-time.sh "<time>"  instead checks a time the user gave (what clock.py reads, local = ET) and prints
#   only `stop<TAB><it in the same format>`; exit 1 "no stop time: cannot read ..." if it cannot.
set -uo pipefail
scripts="$(dirname "${BASH_SOURCE[0]}")"
format='+%a %Y-%m-%d %H:%M:%S %Z'

no_stop_time() {
  echo "no stop time: $1"
  exit 1
}

if [ $# -ge 1 ] && [ -n "$1" ]; then
  e=$(python3 -I "$scripts/clock.py" "$1" 2> /dev/null) || no_stop_time "cannot read '$1'"
  # a time without seconds means any moment of that minute: take its end, the sessions ended just before
  [[ ! "$1" =~ [0-9]:[0-9][0-9] || "$1" =~ :[0-9][0-9]:[0-9][0-9] ]] || e=$((e + 59))
  printf 'stop\t%s\n' "$(LC_ALL=C date -d "@$e" "$format" 2> /dev/null || LC_ALL=C date -r "$e" "$format")"
  exit 0
fi
[ "$(uname -s)" != Darwin ] || exec python3 -I "$scripts/mac_boots.py"
command -v journalctl > /dev/null || no_stop_time "journalctl not found"
out=$(journalctl --list-boots --no-pager 2>&1) || no_stop_time "journalctl --list-boots failed: $out"
# Columns: IDX BOOT-ID FIRST-ENTRY(4 fields: Day Date Time TZ) LAST-ENTRY(4 fields). Header lines are skipped.
stop="" prev_start="" boot_start=""
while read -r idx _ d1 d2 d3 d4 e1 e2 e3 e4 _; do
  case "$idx" in
    -1)
      [ -z "$e4" ] || stop="$e1 $e2 $e3 $e4"
      [ -z "$d4" ] || prev_start="$d1 $d2 $d3 $d4"
      ;;
    0) [ -z "$d4" ] || boot_start="$d1 $d2 $d3 $d4" ;;
  esac
done <<< "$out"
[ -n "$stop" ] || no_stop_time "no previous boot (-1) with an end time in journalctl --list-boots"
date -d "$stop" +%s > /dev/null 2>&1 || no_stop_time "cannot read '$stop'"
printf 'stop\t%s\n' "$stop"
[ -n "$boot_start" ] && printf 'boot\t%s\n' "$boot_start"
[ -n "$prev_start" ] && printf 'prev\t%s\n' "$prev_start"
exit 0
