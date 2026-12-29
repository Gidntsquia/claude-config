#!/bin/bash
# Sourced by the macOS win.sh, win-app.sh and term-open.sh. They need bash 3.2, tmux, python3 and Firefox, and nothing that
# makes macOS ask for a permission: no Accessibility, no Screen Recording, no AppleScript.
#
# An ITEM is one thing the evaluator shows. The openers only record it, in <state>/item/<id>: kind, title, target,
# state=deferred|shown|closed and, once shown, mode=firefox|browser. win.sh opens it. <id> is a number this session gave the
# item, printed and taken where a window handle stands on WSL.

MAC_TOOLS="$(exec readlink -f "${BASH_SOURCE[0]}")"
MAC_TOOLS="${MAC_TOOLS%/*}"
. "$MAC_TOOLS/../common/evsession.sh"

# stand-ins for tests: EVSHOW_TMUX and EVSHOW_OPEN are scripts, EVSHOW_FIREFOX_APP a folder (a missing one = no Firefox)
# shellcheck disable=SC2034  # used by the scripts that source this file
TMUX_BIN="${EVSHOW_TMUX:-tmux}"
# shellcheck disable=SC2034
OPEN_BIN="${EVSHOW_OPEN:-open}"
FF_APP="${EVSHOW_FIREFOX_APP:-/Applications/Firefox.app}"
# shellcheck disable=SC2034
FF_BIN="$FF_APP/Contents/MacOS/firefox"

# sets STATE, this session's state folder; 1 = no session
use_mac_state() {
  STATE=$(ev_state_dir create) || return 1
  [ -n "$STATE" ] || return 1
  [ -d "$STATE/item" ] || mkdir -p "$STATE/item"
}

# item_new <file|term|web> <title> <target>: records an item and prints its id
item_new() {
  local last id
  last=1000
  if [ -s "$STATE/item/.n" ]; then read -r last < "$STATE/item/.n"; fi
  id=$((last + 1))
  echo "$id" > "$STATE/item/.n"
  printf '%s\n' "kind=$1" "title=$2" "target=$3" "state=deferred" > "$STATE/item/$id"
  echo "$id|$2" >> "$STATE/launched.txt"
  echo "$id"
}

# item_get <id> <key>: sets VALUE, empty when the item has none
item_get() {
  local line
  VALUE=""
  [ -f "$STATE/item/$1" ] || return 0
  while IFS= read -r line; do
    [[ $line == "$2="* ]] || continue
    VALUE="${line#*=}"
    return
  done < "$STATE/item/$1"
}

# item_is <id> <key> <value>
item_is() {
  item_get "$1" "$2"
  [ "$VALUE" = "$3" ]
}

# item_set <id> <key> <value>
item_set() {
  local file="$STATE/item/$1" line
  [ -f "$file" ] || return 1
  {
    while IFS= read -r line; do
      [[ $line == "$2="* ]] || printf '%s\n' "$line"
    done < "$file"
    printf '%s\n' "$2=$3"
  } > "$file.tmp"
  mv "$file.tmp" "$file"
}

item_exists() {
  case "$1" in
    '' | *[!0-9]*) return 1 ;;
  esac
  [ -f "$STATE/item/$1" ]
}

# items_titled <text>: the ids, newest first, of the items not closed whose title holds the text
items_titled() {
  local id last=0
  if [ -s "$STATE/item/.n" ]; then read -r last < "$STATE/item/.n"; fi # item_new counts up from 1001
  for ((id = last; id > 1000; id--)); do
    [ -f "$STATE/item/$id" ] || continue
    item_is "$id" state closed && continue
    item_get "$id" title
    case "$VALUE" in
      *"$1"*) echo "$id" ;;
    esac
  done
}
