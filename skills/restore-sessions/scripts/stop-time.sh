#!/usr/bin/env bash
# usage: stop-time.sh [time]
# Prints three lines from `journalctl --list-boots` (times already local = ET):
#   stop<TAB><end time of boot -1>      e.g. "stop	Thu 2026-10-15 04:56:11 EDT"   (the WSL/Windows stop)
#   boot<TAB><start time of boot 0>     e.g. "boot	Thu 2026-10-15 06:13:05 EDT"   (this boot)
#   prev<TAB><start time of boot -1>    e.g. "prev	Wed 2026-10-14 23:40:46 EDT"   (the boot that was stopped)
# Exit 1 with "no stop time: <reason>" when journalctl is missing or boot -1 has no end time.
#   stop-time.sh "<time>"  instead checks a time the user gave (anything `date -d` reads, local = ET) and prints
#   only `stop<TAB><it in the same format>`; exit 1 "no stop time: cannot read ..." if date cannot read it.
set -uo pipefail

no_stop_time() {
  echo "no stop time: $1"
  exit 1
}

if [ $# -ge 1 ] && [ -n "$1" ]; then
  e=$(date -d "$1" +%s 2> /dev/null) || no_stop_time "cannot read '$1'"
  printf 'stop\t%s\n' "$(date -d "@$e" '+%a %Y-%m-%d %H:%M:%S %Z')"
  exit 0
fi
command -v journalctl > /dev/null || no_stop_time "journalctl not found"
out=$(journalctl --list-boots --no-pager 2>&1) || no_stop_time "journalctl --list-boots failed: $out"
# Columns: IDX BOOT-ID FIRST-ENTRY(4 fields: Day Date Time TZ) LAST-ENTRY(4 fields). Header lines are skipped.
prev="" prevstart="" cur=""
while read -r idx _ d1 d2 d3 d4 e1 e2 e3 e4 _; do
  case "$idx" in
    -1)
      [ -z "$e4" ] || prev="$e1 $e2 $e3 $e4"
      [ -z "$d4" ] || prevstart="$d1 $d2 $d3 $d4"
      ;;
    0) [ -z "$d4" ] || cur="$d1 $d2 $d3 $d4" ;;
  esac
done <<< "$out"
[ -n "$prev" ] || no_stop_time "no previous boot (-1) with an end time in journalctl --list-boots"
date -d "$prev" +%s > /dev/null 2>&1 || no_stop_time "cannot read '$prev'"
printf 'stop\t%s\n' "$prev"
[ -n "$cur" ] && printf 'boot\t%s\n' "$cur"
[ -n "$prevstart" ] && printf 'prev\t%s\n' "$prevstart"
exit 0
