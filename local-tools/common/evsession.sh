#!/bin/bash
# Sourced by the window tools. Finds THIS session's state folder, so that two evaluator sessions never see each other's
# windows, terminal or pictures:
#   EVSHOW_STATE=<dir>            that folder
#   else $CLAUDE_CODE_SESSION_ID  ~/.claude/local-tools/evshow.state/<session id>; the id is the name of the session's
#                                 transcript, ~/.claude/projects/<slug of the folder>/<id>.jsonl
#   else (a plain shell)          the newest state folder whose transcript belongs to the current folder; if there is none,
#                                 one named after the newest transcript there

EVROOT="$HOME/.claude/local-tools/evshow.state"
EASTERN="EST5EDT,M3.2.0,M11.1.0" # US Eastern time with its summer rule written out: right without time-zone data too

is_wsl() { grep -qi microsoft /proc/version 2> /dev/null; }

# wsl_only <script name>: ends the script that calls it anywhere but on WSL
wsl_only() {
  is_wsl && return
  echo "$1: WSL only (this is $(uname))" >&2
  exit 1
}

# clock: sets NOW, the Eastern clock, HH:MM:SS.mmm; et prints it
clock() {
  NOW=$(TZ="$EASTERN" exec date +%T.%N)
  case "$NOW" in
    *[!0-9:.]* | *.) # macOS: date knows no %N
      NOW=$(TZ="$EASTERN" exec python3 -I -c 'import datetime; print(datetime.datetime.now().strftime("%H:%M:%S.%f")[:12])')
      ;;
    *) NOW="${NOW:0:12}" ;;
  esac
}
et() {
  clock
  echo "$NOW"
}

# ancestor_tty: the terminal of the nearest process above this one that has one. A session's shell commands have none of
# their own, and outside tmux's environment nothing else says where the session runs.
ancestor_tty() {
  local pid=$$ tty _
  for _ in 1 2 3 4 5 6 7 8 9 10; do
    tty=$(ps -o tty= -p "$pid" 2> /dev/null | tr -d ' ')
    case "$tty" in
      '' | '??' | '?') ;;
      *)
        echo "/dev/$tty"
        return
        ;;
    esac
    pid=$(ps -o ppid= -p "$pid" 2> /dev/null | tr -d ' ')
    [ "${pid:-1}" -gt 1 ] 2> /dev/null || return 0
  done
}

ev_transcripts_dir() {
  local here
  here=$(pwd)
  echo "${EVSHOW_TRANSCRIPTS:-$HOME/.claude/projects/${here//[^A-Za-z0-9]/-}}"
}

# the transcript of this session: by its id when that is known, else the newest one of this folder
ev_pick_transcript() {
  local dir newest
  dir=$(ev_transcripts_dir)
  if [ -z "${EVSHOW_TRANSCRIPTS:-}" ] && [ -n "${CLAUDE_CODE_SESSION_ID:-}" ] && [ -f "$dir/$CLAUDE_CODE_SESSION_ID.jsonl" ]; then
    echo "$dir/$CLAUDE_CODE_SESSION_ID.jsonl"
    return 0
  fi
  # ls, not bash's -nt: that compares whole seconds, and two sessions may write in the same one
  IFS= read -r newest < <(exec ls -t "$dir"/*.jsonl 2> /dev/null) && echo "$newest"
  return 0
}

# the state folder of a plain shell
ev_state_by_folder() {
  local dir state transcript
  dir=$(ev_transcripts_dir)
  while IFS= read -r state; do
    transcript=$(cat "$state/transcript" 2> /dev/null)
    case "$transcript" in
      "$dir"/*)
        echo "${state%/}"
        return
        ;;
    esac
  done < <(ls -td "$EVROOT"/*/ 2> /dev/null)
  transcript=$(ev_pick_transcript)
  [ -n "$transcript" ] || return 1
  transcript="${transcript##*/}"
  echo "$EVROOT/${transcript%.jsonl}"
}

# ev_state_dir [create]: prints the session's state folder, which may not exist yet; "create" makes it. No session: exit 1.
ev_state_dir() {
  local state
  if [ -n "${EVSHOW_STATE:-}" ]; then
    state="$EVSHOW_STATE"
  elif [ -n "${CLAUDE_CODE_SESSION_ID:-}" ]; then
    state="$EVROOT/$CLAUDE_CODE_SESSION_ID"
  else
    state=$(ev_state_by_folder) || return 1
  fi
  if [ "${1:-}" = create ] && [ ! -d "$state" ]; then mkdir -p "$state"; fi
  echo "$state"
}
