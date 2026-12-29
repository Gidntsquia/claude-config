#!/bin/bash
# Shows evaluator items the instant the user's AskUserQuestion answer lands, without waiting for the model's next command:
# a watcher (evshow_watch.py) follows this session's transcript and runs `evshow.sh fired`. Every item is opened hidden before
# it is armed (win-app.sh --hidden, term-open.sh), so a show only has to move a window. State is per session: evsession.sh.
#
# The window work is in win.sh, of which each install has its own OS's. On WSL the show is followed by a capture of the
# display; while the readiness question is open a loop captures it too, and a sampler notes the order of the windows (noflash).
# On a Mac the item opens as a page in a Firefox of its own: no capture, no places, and the terminal is never moved.
#
# Settings: EVSHOW_TERM and EVSHOW_ITEM = "X Y W H", where the terminal and the item go. For tests: EVSHOW_OS=wsl|mac|other,
# EVSHOW_TOOLS=<folder of the tools>, EVSHOW_WIN=<stand-in for win.sh>, EVSHOW_TERMHWND=<window taken for the terminal>,
# EVSHOW_TRANSCRIPTS=<folder>, EVSHOW_BEHIND=1 (windows stay under all others).

usage() {
  cat << 'HELP'
usage: evshow.sh <command>     shows the evaluator's items, each the moment the user answers the question before it
  arm first "<title1>" ["<title2>" ...]   before the readiness question, with every item already opened hidden, in the
                              order they are asked: the answer "Yes" shows the first one
  wait [seconds]              the first command after every answer: waits for the show, prints its log ("shown: ...",
                              exit 1 "not shown: ...") and arms the next title
  end                         after the last answer: closes the current item and puts the terminal back
  arm next <old id> "<title>" arms one title by hand, after an item was opened again; <old id> 0 = nothing to close
  path shown|gate|zlog|dir    where this session's picture after a show, picture of the open question, window samples or
                              state folder is
  noflash                     "no-flash: PASS (...)", or "no-flash: FAIL (...)" and exit 1: did a window show too early?
  disarm | status | history
With nothing armed for this session: "no session", exit 1.
HELP
}

set -u
TOOLS="${EVSHOW_TOOLS:-$HOME/.claude/local-tools}"
WIN="${EVSHOW_WIN:-$TOOLS/win.sh}"
. "$TOOLS/evsession.sh"

if [ -n "${EVSHOW_OS:-}" ]; then
  EVOS=$EVSHOW_OS
elif [[ ${OSTYPE:-} == darwin* ]]; then
  EVOS=mac
elif is_wsl; then
  EVOS=wsl
else
  EVOS=other
fi
if [ "$EVOS" = other ] && [ -z "${EVSHOW_WIN:-}" ]; then
  echo "evshow.sh: no window tools for this OS (this is $(uname))" >&2
  exit 1
fi
if [ "$EVOS" = wsl ]; then
  . "$TOOLS/winenv.sh"
  ID_WORD=HWND
  TERM_PLACE=${EVSHOW_TERM:-"0 0 1020 1400"}
  ITEM_PLACE=${EVSHOW_ITEM:-"1030 0 1530 1400"}
else
  ID_WORD=id
  TERM_PLACE="0 0 0 0"
  ITEM_PLACE="0 0 0 0"
fi

# ---- the session's state folder (STATE) --------------------------------------------------------------------------------

use_session() {
  STATE=$(ev_state_dir) || {
    echo "no session"
    exit 1
  }
  export EVSHOW_STATE="$STATE"
}

# the same for a command that works on armed items
use_armed_session() {
  STATE=$(ev_state_dir) || STATE=""
  if [ -z "$STATE" ] || [ ! -e "$STATE/mode" ]; then
    echo "no session: nothing armed for this session (state dir ${STATE:-none}); run evshow.sh arm first ... first"
    exit 1
  fi
  export EVSHOW_STATE="$STATE"
}

# state <file>: what the state file holds, nothing when it is not there
state() {
  local text
  [ -r "$STATE/$1" ] || return 1
  IFS= read -r -d '' text < "$STATE/$1" || true # the whole file, read by bash itself: these files are read at every show
  printf '%s' "$text"
}

# load <variable> <file>: the same into a variable, empty when there is none
load() {
  local text=""
  if [ -r "$STATE/$2" ]; then IFS= read -r -d '' text < "$STATE/$2" || true; fi
  printf -v "$1" '%s' "${text%$'\n'}"
}

# forget <file>...: removes those of the state files that are there
forget() {
  local name there=()
  for name in "$@"; do
    [ ! -e "$STATE/$name" ] || there+=("${STATE:?}/${name:?}")
  done
  [ ${#there[@]} -eq 0 ] || rm -f "${there[@]}"
}

# the start of the session's id, for the names of its pictures
short_id() {
  local id="${STATE##*/}"
  echo "${id:0:8}"
}

# hist <line>...: each line that is not empty, in the history of the run and in the log of this show
hist() {
  local line
  for line in "$@"; do
    [ -n "$line" ] || continue
    printf '%s\n' "$line" >> "$STATE/history"
    printf '%s\n' "$line" >> "$STATE/log"
  done
}

# One show at a time: flock where there is one (Linux), else a lock folder (macOS).
lock() {
  if command -v flock > /dev/null 2>&1; then
    exec 9> "$STATE/lock"
    flock -n 9 && return
    exec 9>&-
    return 1
  fi
  mkdir "$STATE/lock.d" 2> /dev/null
}

unlock() {
  if command -v flock > /dev/null 2>&1; then exec 9>&-; else rmdir "$STATE/lock.d" 2> /dev/null; fi
}

# ms_between: sets MS, the milliseconds from clock time $1 to $2 (HH:MM:SS.mmm), the short way round: 23:59:59 to 00:00:01 is 2000, not -86398000
ms_between() {
  local from to
  from=$(((10#${1:0:2} * 3600 + 10#${1:3:2} * 60 + 10#${1:6:2}) * 1000 + 10#${1:9:3}))
  to=$(((10#${2:0:2} * 3600 + 10#${2:3:2} * 60 + 10#${2:6:2}) * 1000 + 10#${2:9:3}))
  MS=$(((to - from + 129600000) % 86400000 - 43200000))
}

# secs: sets SECS, the seconds between them, to the hundredth: 1.5, 0.07, -2.0
secs() {
  local ms sign="" hundredths text
  ms_between "$1" "$2"
  ms=$MS
  [ "$ms" -ge 0 ] || sign=- ms=$((-ms))
  hundredths=$(((ms + 5) / 10))
  printf -v text '%d.%02d' $((hundredths / 100)) $((hundredths % 100))
  SECS="$sign${text%0}"
}

# ---- what runs beside a question ---------------------------------------------------------------------------------------

# in_background <command>...: in a process group of its own where the OS has setsid, so the group can be ended at once
in_background() {
  if command -v setsid > /dev/null 2>&1; then setsid "$@" & else "$@" & fi
}

# stop <pid file>: ends the process named in the file, its children and its group
stop() {
  local file="$1" pid
  [ -e "$STATE/$file" ] || return 0
  load pid "$file"
  pkill -P "$pid" 2> /dev/null
  kill -- "-$pid" 2> /dev/null
  kill "$pid" 2> /dev/null
  forget "$file"
}

# start_watcher <first|next|last>: follows the transcript until the answer (last: until the question)
start_watcher() {
  local transcript
  load transcript transcript
  TZ="$EASTERN" nohup python3 -I "$TOOLS/evshow_watch.py" "$transcript" "$1" "$STATE" >> "$STATE/watch.err" 2>&1 &
  echo $! > "$STATE/pid"
}

# Pictures of the screen while the question is open, the last four kept. It ends with the answer, with the session's
# watcher, or after 30 minutes, so that an unanswered question does not leave it running.
gateloop() {
  local i=0 start=$SECONDS watcher picture
  watcher=$(state pid)
  while [ ! -e "$STATE/answer" ] && [ ! -e "$STATE/done" ] && [ $((SECONDS - start)) -lt 1800 ]; do
    [ -z "$watcher" ] || kill -0 "$watcher" 2> /dev/null || return 0
    if picture=$("$TOOLS/screen-capture.sh" "evshow-gate-$(short_id)-$((i % 4))"); then
      echo "$(et) $picture" >> "$STATE/gates"
      i=$((i + 1))
    fi
    sleep 1
  done
}

# the last of those pictures that was finished before the answer; says whether it shows the question
pick_gate() {
  local answer question best="" finished="" time picture note
  answer=$(state answer)
  question=$(state question-ts)
  [ -s "$STATE/gates" ] || {
    hist "gate-capture: none taken"
    return
  }
  while read -r time picture; do
    if [ -n "$answer" ] && ms_between "$time" "$answer" && [ "$MS" -gt 0 ]; then
      best=$picture
      finished=$time
    fi
  done < "$STATE/gates"
  [ -n "$best" ] || {
    hist "gate-capture: none finished before the answer"
    return
  }
  cp "$best" "$STATE/gate.png" 2> /dev/null
  echo "$STATE/gate.png" > "$STATE/gate-capture"
  note="finished BEFORE the question appeared; the question was open for less than one capture period"
  if [ -n "$question" ] && ms_between "$question" "$finished" && [ "$MS" -gt 0 ]; then
    note="taken while the question was open"
  fi
  hist "gate-capture $STATE/gate.png (finished $finished ET, question emitted ${question:-?}, answered $answer: $note)"
}

# ---- one show ----------------------------------------------------------------------------------------------------------

# terminal: sets TERMINAL, the one `win.sh me` found, if any
terminal() {
  TERMINAL="${EVSHOW_TERMHWND:-}"
  if [ -z "$TERMINAL" ] && [ -f "$STATE/term" ]; then read -r TERMINAL _ < "$STATE/term"; fi
}

# after <words>: sets AFTER to what follows them on the first line of SHOW_OUT that opens with them; 1 = no such line
after() {
  local line
  AFTER=""
  while IFS= read -r line; do
    [[ $line == "$1"* ]] || continue
    AFTER="${line#"$1"}"
    return
  done <<< "$SHOW_OUT"
  return 1
}

# open_item <first|next> <title> <old id> <path for the picture>: sets SHOW_OUT, win.sh's lines, and SHOW_RC
open_item() {
  local mode=$1 title=$2 old=$3 picture=$4 window
  local ix iy iw ih tx ty tw th
  read -r ix iy iw ih <<< "$ITEM_PLACE"
  read -r tx ty tw th <<< "$TERM_PLACE"
  terminal
  window=$TERMINAL
  if [ "$mode" = first ]; then
    SHOW_OUT=$("$WIN" start "$title" "$ix" "$iy" "$iw" "$ih" 5 "$tx" "$ty" "$tw" "$th" "$window" "$picture")
    SHOW_RC=$?
    if after 'fginfo ' && [ -n "$AFTER" ]; then echo "$AFTER" > "$STATE/term"; fi
  else # with the terminal's place: one maximized since may lie over the item's
    SHOW_OUT=$("$WIN" next "$old" "$title" "$ix" "$iy" "$iw" "$ih" 5 "$window" "$picture" "$tx" "$ty" "$tw" "$th")
    SHOW_RC=$?
  fi
}

# The saved terminal window is gone when its tab moved to another window or the session was resumed elsewhere.
terminal_found_again() {
  local before
  terminal
  before=$TERMINAL
  [ -n "$before" ] && [ -z "${EVSHOW_TERMHWND:-}" ] || return 1
  [[ $SHOW_OUT == *"window $before no longer exists"* ]] || return 1
  hist "terminal $before no longer exists; looking for it again: $("$WIN" me 2>&1 | tail -1)"
  terminal
  [ "$TERMINAL" != "$before" ]
}

# shown_at <picture> <time the helper ended>: sets SHOWN_AT, when the item was in place. The picture is taken right after the checks of the
# show pass, so its file has the time; on a Mac win.sh says it.
shown_at() {
  local at=""
  if [ "$EVOS" != wsl ]; then
    after 'shown-at ' || true
    at=$AFTER
  elif was_shown && [ -f "$1" ]; then
    at=$(TZ="$EASTERN" stat -c %y "$1" | cut -d' ' -f2 | cut -c1-12)
  fi
  SHOWN_AT="${at:-$2}"
}

was_shown() { after 'shown: '; }

# fire <who> <answer time or "">: runs the armed show once, whoever asks first, and writes its exit code to <state>/done
fire() {
  local who=$1 answer=$2 mode title old started ended at picture="" win_picture="" elapsed=""
  lock || return 0
  if [ -e "$STATE/done" ]; then
    unlock
    return 0
  fi
  clock
  echo "$NOW" > "$STATE/started" # `wait` waits for a show that has started
  load mode mode
  load title title
  load old old
  : "${old:=0}"
  stop gatepid
  if [ "$EVOS" = wsl ]; then
    picture="$WIN_HOME/evshow-shown-$(short_id)-$(date +%s).png"
    win_picture="$WIN_HOME_W\\$(basename "$picture")"
  fi
  clock
  started=$NOW
  open_item "$mode" "$title" "$old" "$win_picture"
  if terminal_found_again; then open_item "$mode" "$title" "$old" "$win_picture"; fi
  clock
  ended=$NOW
  shown_at "$picture" "$ended"
  at=$SHOWN_AT
  if [ -n "$answer" ]; then
    secs "$answer" "$at"
    elapsed="elapsed $SECS s (answer -> shown)"
  fi

  hist "fired-by $who" "${answer:+answer $answer (transcript timestamp, ET)}" "show-start $started" \
    "shown-at $at (process done $ended)" "$elapsed" \
    "$SHOW_OUT" "rc $SHOW_RC"
  # the window of a failed show is closed; the other items stay
  if [ "$SHOW_RC" -ne 0 ]; then hist "$("$WIN" close-cloaked "$title" 2>&1)"; fi
  if was_shown; then
    echo "${AFTER%% *}" > "$STATE/current"
    echo "$at" > "$STATE/last-shown"
    if [ -f "$picture" ]; then
      cp "$picture" "$STATE/shown.png"
      hist "capture $STATE/shown.png (copy of $picture, taken after shown)"
    fi
  fi
  if [ "$mode" = first ] && [ "$EVOS" = wsl ]; then pick_gate; fi
  echo "$SHOW_RC" > "$STATE/done"
  unlock
}

# arm <first|next> <title> <old id>: the files of one show, and the watcher that runs it
arm() {
  local mode=$1 title=$2 old=$3 transcript pid
  disarm
  forget log "done" lock started mode title old answer question-ts gates
  [ ! -d "$STATE/lock.d" ] || rmdir "$STATE/lock.d" 2> /dev/null
  if [ "$mode" = first ] || [ ! -s "$STATE/transcript" ]; then
    transcript=$(ev_pick_transcript)
    [ -n "$transcript" ] || {
      echo "no transcript found in $(ev_transcripts_dir)"
      exit 1
    }
    echo "$transcript" > "$STATE/transcript"
  fi
  echo "$mode" > "$STATE/mode"
  printf '%s' "$title" > "$STATE/title"
  echo "$old" > "$STATE/old"
  clock
  hist "$NOW armed $mode '$title'"
  start_watcher "$mode"
  if [ "$mode" = first ] && [ "$EVOS" = wsl ]; then
    in_background "$0" gateloop > /dev/null 2>&1
    echo $! > "$STATE/gatepid"
    in_background "$WIN" zlog 1800 > "$STATE/zlog" 2> /dev/null
    echo $! > "$STATE/zpid"
  fi
  load pid pid
  load transcript transcript
  echo "armed $mode '$title' (watcher pid $pid, transcript $transcript, state $STATE)"
}

disarm() {
  stop pid
  stop gatepid
}

# ---- the commands ------------------------------------------------------------------------------------------------------

arm_command() {
  STATE=$(ev_state_dir create) || {
    echo "no session: no transcript for this cwd (set EVSHOW_STATE or run inside a Claude Code session)"
    exit 1
  }
  export EVSHOW_STATE="$STATE"
  local mode=${1:-}
  [ $# -gt 0 ] && shift
  case "$mode" in
    first)
      [ $# -ge 1 ] || {
        echo "usage: arm first \"<title1>\" [\"<title2>\" ...]"
        exit 1
      }
      stop zpid
      # <state>/term, from `win.sh me`, stays
      forget history queue idx current last-shown gate.png shown.png gate-capture transcript zlog
      printf '%s\n' "$@" > "$STATE/queue"
      echo 1 > "$STATE/idx"
      echo "queue: $# item(s) (session ${STATE##*/})"
      arm first "$1" 0
      ;;
    next)
      [ $# -ge 2 ] || {
        echo "usage: arm next <oldHWND> \"<title>\""
        exit 1
      }
      [ -e "$STATE/queue" ] || {
        echo "no session: nothing armed for this session ($STATE)"
        exit 1
      }
      arm next "$2" "$1"
      ;;
    *)
      echo "usage: arm first|next ..."
      exit 1
      ;;
  esac
}

path_command() {
  use_session
  case "${1:-}" in
    shown) if [ "$EVOS" = mac ]; then echo "no picture (macOS)"; else echo "$STATE/shown.png"; fi ;;
    gate) echo "$STATE/gate.png" ;;
    zlog) echo "$STATE/zlog" ;;
    dir | "") echo "$STATE" ;;
    *)
      echo "usage: path shown|gate|zlog|dir"
      exit 1
      ;;
  esac
}

# wait_for_show <seconds>: until the show is done, and runs it itself after 1.5 s without the watcher. A show that has
# started is given EVSHOW_SLOW_S seconds (100; Windows once took 78 to start the helper): opening the item again now would
# leave two windows, the first of which still shows itself later.
wait_for_show() {
  local seconds=$1 limit=${EVSHOW_SLOW_S:-100} tenths=0 called
  local slow="the show is slow" unfinished="the helper did not finish"
  if [ "$EVOS" = wsl ]; then
    slow="Windows is slow to start the helper"
    unfinished="Windows did not run the helper"
  fi
  clock
  called=$NOW
  while [ ! -e "$STATE/done" ] && [ $tenths -lt $((seconds * 10)) ]; do
    sleep 0.1
    tenths=$((tenths + 1))
    if [ $tenths -ge 15 ] && [ ! -e "$STATE/done" ]; then
      fire "wait-fallback (watcher did not fire by $called)" "$(state answer)"
    fi
  done
  echo "wait-called $called (session ${STATE##*/})"
  state log
  if [ ! -e "$STATE/done" ] && [ -e "$STATE/started" ]; then
    echo "wait: show started $(state started) is still running after ${seconds}s ($slow); waiting up to ${limit}s in all"
    while [ ! -e "$STATE/done" ] && [ $tenths -lt $((limit * 10)) ]; do
      sleep 0.1
      tenths=$((tenths + 1))
    done
    [ -e "$STATE/done" ] || {
      echo "not shown: show started $(state started) did not finish within ${limit}s ($unfinished)"
      exit 1
    }
    tail -n +2 "$STATE/log" 2> /dev/null
  fi
  [ -e "$STATE/done" ] || {
    echo "not shown: nothing fired within ${seconds}s"
    exit 1
  }
}

wait_command() {
  local current index count=0 line title=""
  use_armed_session
  wait_for_show "${1:-8}"
  grep -q '^shown: ' "$STATE/log" || exit "$(state "done")"
  load current current
  load index idx
  : "${index:=0}"
  if [ -f "$STATE/queue" ]; then
    while IFS= read -r line; do
      count=$((count + 1))
      [ "$count" -ne $((index + 1)) ] || title=$line
    done < "$STATE/queue"
  fi
  [ -s "$STATE/term" ] && echo "terminal (saved fginfo): $(state term)"
  if [ "$index" -gt 0 ] && [ "$index" -lt "$count" ]; then
    echo $((index + 1)) > "$STATE/idx"
    arm next "$title" "$current"
    echo "item $index of $count shown ($ID_WORD $current); next item $((index + 1)) armed: on the answer it closes $current" \
      "and shows '$title'. Ask this item's question NOW (no capture read)."
  else
    # only to log how soon the last item's question came
    if [ -s "$STATE/transcript" ]; then start_watcher last; fi
    echo "item $index of $count shown ($ID_WORD $current); LAST item: ask its question NOW; after its answer run:" \
      "evshow.sh end"
  fi
}

end_command() {
  local current window left top width height maximized
  use_armed_session
  disarm
  load current current
  if [ -n "$current" ]; then
    "$WIN" untop "$current"
    "$WIN" close "$current"
    forget current
  fi
  stop zpid
  "$WIN" close-cloaked
  if [ "$EVOS" = mac ]; then
    echo "now unchanged" # the terminal was never moved
  else
    if [ -s "$STATE/term" ]; then
      read -r window left top width height maximized < "$STATE/term"
      echo "saved $window $left $top $width $height $maximized"
      "$WIN" setwin "$window" "$left" "$top" "$width" "$height" "$maximized"
    fi
    sleep 1 # the moved terminal settles
  fi
  echo "list-topmost:"
  "$WIN" list-topmost
  echo "ended $(et)" >> "$STATE/history"
  forget mode
}

case "${1:-}" in
  arm)
    shift
    arm_command "$@"
    ;;
  wait) wait_command "${2:-}" ;;
  end) end_command ;;
  fired) # by the watcher, with the time of the answer
    use_armed_session
    fire watcher "${2:-}"
    ;;
  gateloop) # by `arm first`
    use_session
    gateloop
    ;;
  path) path_command "${2:-}" ;;
  noflash)
    use_session
    if [ "$EVOS" = mac ]; then
      echo "no-flash: not measured (macOS)" # nothing opens there before its show
    else
      python3 -I "$TOOLS/evshow_noflash.py" "$STATE"
    fi
    ;;
  disarm)
    use_session
    disarm
    echo "disarmed (${STATE##*/})"
    ;;
  status)
    use_session
    echo "state $STATE"
    ls -la "$STATE"
    state log
    ;;
  history)
    use_session
    state history
    ;;
  *)
    usage
    exit 1
    ;;
esac
