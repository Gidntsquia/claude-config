#!/bin/bash
# Sourced by the macOS win.sh, win-app.sh and term-open.sh. They need bash 3.2, tmux, python3 and Firefox, and nothing that
# makes macOS ask for a permission: no Accessibility, no Screen Recording, no AppleScript.
#
# An ITEM is one thing the evaluator shows. The openers only record it, in <state>/item/<id>: kind, title, target,
# state=deferred|shown|closed and, once shown, mode=firefox|browser. win.sh opens it. <id> is a number this session gave the
# item, printed and taken where a window handle stands on WSL.

MAC_TOOLS="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"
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
  mkdir -p "$STATE/item"
}

# item_new <file|term|web> <title> <target>: records an item and prints its id
item_new() {
  local last id
  last=$(cat "$STATE/item/.n" 2> /dev/null || echo 1000)
  id=$((last + 1))
  echo "$id" > "$STATE/item/.n"
  printf '%s\n' "kind=$1" "title=$2" "target=$3" "state=deferred" > "$STATE/item/$id"
  echo "$id|$2" >> "$STATE/launched.txt"
  echo "$id"
}

item_get() { sed -n "s/^$2=//p" "$STATE/item/$1" 2> /dev/null | head -1; }

# item_set <id> <key> <value>
item_set() {
  local file="$STATE/item/$1"
  [ -f "$file" ] || return 1
  grep -v "^$2=" "$file" > "$file.tmp"
  echo "$2=$3" >> "$file.tmp"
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
  local id
  for id in $( (cd "$STATE/item" 2> /dev/null && printf '%s\n' *) | grep -E '^[0-9]+$' | sort -rn); do
    [ "$(item_get "$id" state)" = closed ] && continue
    case "$(item_get "$id" title)" in
      *"$1"*) echo "$id" ;;
    esac
  done
}
