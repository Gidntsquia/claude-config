#!/bin/bash
# Shows evaluator items the instant the user's AskUserQuestion answer lands, without waiting for the model's next command.
# It watches THIS session's transcript (~/.claude/projects/<cwd slug>/<session id>.jsonl). ALL items are opened HIDDEN
# (win-app.sh --hidden / term-open.sh: hooked at creation, off-screen + alpha 0, no taskbar button) before
# arming; nothing is launched after the readiness answer.
#   evshow.sh arm first "<title1>" ["<title2>" ...]   -> before the readiness question. Queue of every item's unique title,
#        in asking order, all already opened hidden. Starts the watcher and a gate-capture loop (captures the screen every
#        ~2.5 s while the question is open). On the answer "Yes": fginfo + place terminal 0 0 1020 1400 + show "<title1>"
#        1030 0 1530 1400 + capture, in ONE PowerShell process; picks the last gate capture finished while the question was open.
#   evshow.sh wait [timeout-s]        -> the FIRST command after every answer. Blocks until the show (and its capture) is done,
#        prints the log: answer time, shown:, elapsed s, capture path; copies the capture to <state>/shown.png (and the
#        gate capture to <state>/gate.png after the readiness answer). Then it auto-arms the NEXT title of the queue
#        (on that answer: untop+close the current item, show the next, capture). If the watcher did not fire within 1.5 s it
#        fires the show itself. Exit 1 on "not shown". Ask the item question right after `shown:`; read the captures only
#        on `not shown` or an answer other than Works.
#   evshow.sh arm next <oldHWND> "<title>"  -> manual re-arm (e.g. after a reopen with a fresh title); 0 = nothing to close.
#   evshow.sh end                     -> after the last answer: untop+close the current item, restore the terminal with the
#        saved fginfo line (prints the `now` line), disarm, list-topmost.
#   evshow.sh path shown|gate|zlog|dir -> this session's shown.png / gate.png / zlog (100 ms z-order samples) / state dir path
#   evshow.sh noflash                 -> "no-flash: PASS (...)" or "no-flash: FAIL (...)": no run window un-cloaked and on-screen in
#        the zlog before its own show-start, every hidden: line's exposure (hidden-ms - visible-ms) <= 16 (exit 1 on FAIL); quote it in EVAL.md
#   evshow.sh disarm | status | history
# State is PER SESSION: ~/.claude/local-tools/evshow.state/<session id>/ (EVSHOW_STATE=<dir> overrides; see evsession.sh).
# wait / next / end act only on windows in that session's launched.txt and restore only that session's terminal;
# with nothing armed for this session they print `no session` and exit 1.
# Geometry: terminal 0 0 1020 1400, item 1030 0 1530 1400 (EVSHOW_TERM="X Y W H" EVSHOW_ITEM="X Y W H" override);
# EVSHOW_TRANSCRIPTS=<dir> takes the newest *.jsonl there as the transcript (eval harness); EVSHOW_BEHIND=1 = windows
# go to the very bottom of the z-order (see win.sh). EVSHOW_TERMHWND=<HWND> uses that window as the terminal (tests).
# This file is the same on every OS; the window work is in win.sh, of which each install has its own OS's (wsl/ or macos/).
# EVOS: wsl = whole-display captures, gate loop, z-order sampler, pixel geometry above; mac = the item opens as a
# page in a Firefox of its own (win.sh: `shown: <id> <title> mode=firefox`), no geometry is used, there is no picture
# (`path shown` prints `no picture (macOS)`), `noflash` is not measured, and `end` prints `now unchanged`: the terminal is never moved.
case "$(uname -s)" in Darwin) EVOS=mac;; *) if grep -qi microsoft /proc/version 2>/dev/null; then EVOS=wsl; else EVOS=other; fi;; esac
EVOS=${EVSHOW_OS:-$EVOS}   # EVSHOW_OS=wsl|mac|other (tests)
T="${EVSHOW_TOOLS:-$HOME/.claude/local-tools}"   # EVSHOW_TOOLS=<dir> = where the tools are (tests run them from the repo)
if [ "$EVOS" = other ] && [ -z "${EVSHOW_WIN:-}" ]; then echo "evshow.sh: no window tools for this OS (this is $(uname))" >&2; exit 1; fi
set -u
. "$T/evsession.sh"
[ "$EVOS" = wsl ] && . "$T/winenv.sh"
W="${EVSHOW_WIN:-$T/win.sh}"   # EVSHOW_WIN=<script> stands in for win.sh (tests)
PY="$T/evshow_watch.py"
CAP="$T/screen-capture.sh"
case "$(date +%N 2>/dev/null)" in
  ''|*[!0-9]*) et() { python3 -I -c 'import datetime,zoneinfo; print(datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%H:%M:%S.%f")[:12])'; };;
  *) et() { TZ=America/New_York date +%T.%N | cut -c1-12; };;
esac
if [ "$EVOS" = wsl ]; then IDW=HWND; SLOW="Windows is slow to start the helper"; SLOW2="Windows did not run the helper"
else IDW=id; SLOW="the show is slow"; SLOW2="the helper did not finish"; fi
SETSID=$(command -v setsid 2>/dev/null || true)
# one show at a time: flock where it exists (Linux), else a lock folder (macOS has no flock)
lock() { if command -v flock >/dev/null 2>&1; then exec 9>"$D/lock"; flock -n 9 || { exec 9>&-; return 1; }; else mkdir "$D/lock.d" 2>/dev/null || return 1; fi; }
unlock() { if command -v flock >/dev/null 2>&1; then exec 9>&-; else rmdir "$D/lock.d" 2>/dev/null; fi; }
# milliseconds from clock time $1 to $2 (HH:MM:SS.mmm), the short way round: 23:59:59 to 00:00:01 is 2000, not -86398000
ms_between() {
  local from to
  from=$(((10#${1:0:2} * 3600 + 10#${1:3:2} * 60 + 10#${1:6:2}) * 1000 + 10#${1:9:3}))
  to=$(((10#${2:0:2} * 3600 + 10#${2:3:2} * 60 + 10#${2:6:2}) * 1000 + 10#${2:9:3}))
  echo $(((to - from + 129600000) % 86400000 - 43200000))
}
secs() { python3 -I -c 'import sys; print(round(int(sys.argv[1]) / 1000, 2))' "$(ms_between "$1" "$2")"; }
TERMG=${EVSHOW_TERM:-"0 0 1020 1400"}; ITEMG=${EVSHOW_ITEM:-"1030 0 1530 1400"}
hist() { local x; for x in "$@"; do [ -n "$x" ] && printf '%s\n' "$x" | tee -a "$D/history" >> "$D/log"; done; }
need_session() {  # wait/next/end/fired/gateloop: something must be armed for this session
  if [ -z "$D" ] || [ ! -e "$D/mode" ]; then echo "no session: nothing armed for this session (state dir ${D:-none}); run evshow.sh arm first ... first"; exit 1; fi; }

pick_gate() {  # the last gate capture finished before the answer; says whether the question was already on screen
  local ans ask best="" bestt="" t p
  ans=$(cat "$D/answer" 2>/dev/null); ask=$(cat "$D/question-ts" 2>/dev/null)
  [ -s "$D/gates" ] || { hist "gate-capture: none taken"; return; }
  while read -r t p; do
    if [ -n "$ans" ] && [ "$(ms_between "$t" "$ans")" -gt 0 ]; then best=$p; bestt=$t; fi
  done < "$D/gates"
  [ -n "$best" ] || { hist "gate-capture: none finished before the answer"; return; }
  cp "$best" "$D/gate.png" 2>/dev/null; echo "$D/gate.png" > "$D/gate-capture"
  if [ -n "$ask" ] && [ "$(ms_between "$ask" "$bestt")" -gt 0 ]; then
    hist "gate-capture $D/gate.png (finished $bestt ET, question emitted $ask, answered $ans: taken while the question was open)"
  else
    hist "gate-capture $D/gate.png (finished $bestt ET, question emitted ${ask:-?}, answered $ans: finished BEFORE the question appeared; the question was open for less than one capture period)"
  fi; }

fire() {  # runs the armed show once (lock), logs, marks $D/done. $1 = who fired, $2 = answer time (ET) or ""
  lock || return 0
  [ -e "$D/done" ] && { unlock; return 0; }
  local mode title old out rc t0 t1 capw capl g
  et > "$D/started"   # `wait` reads this: a show that has started but not finished is waited for, not reported as "nothing fired"
  mode=$(cat "$D/mode"); title=$(cat "$D/title"); old=$(cat "$D/old" 2>/dev/null || echo 0)
  if [ -e "$D/gatepid" ]; then kill -- -"$(cat "$D/gatepid")" 2>/dev/null; pkill -P "$(cat "$D/gatepid")" 2>/dev/null; rm -f "$D/gatepid"; fi
  if [ "$EVOS" = wsl ]; then capl="$WIN_HOME/evshow-shown-$SID8-$(date +%s).png"; capw="$WIN_HOME_W\\$(basename "$capl")"
  else capl=""; capw=""; TERMG="0 0 0 0"; ITEMG="0 0 0 0"; fi   # mac: no picture, no geometry (the item opens in a Firefox of its own)
  t0=$(et); read -r ix iy iw ih <<<"$ITEMG"; read -r tx ty tw th <<<"$TERMG"
  local term try
  for try in 1 2; do
    term=${EVSHOW_TERMHWND:-$(cut -d' ' -f1 "$D/term" 2>/dev/null)}   # the terminal `win.sh me` found; `start` with none takes the foreground window
    if [ "$mode" = first ]; then
      out=$("$W" start "$title" "$ix" "$iy" "$iw" "$ih" 5 "$tx" "$ty" "$tw" "$th" "$term" "$capw"); rc=$?
      local fg; fg=$(printf '%s\n' "$out" | grep '^fginfo ' | cut -d' ' -f2-); [ -n "$fg" ] && echo "$fg" > "$D/term"
    else   # the terminal's place goes along: a terminal lying over the item's place (maximized after a failed first show) is moved first
      out=$("$W" next "$old" "$title" "$ix" "$iy" "$iw" "$ih" 5 "$term" "$capw" "$tx" "$ty" "$tw" "$th"); rc=$?
    fi
    # the saved terminal window is gone (the tab moved to another window, the session was resumed elsewhere): find it again, once
    if [ "$try" = 1 ] && [ -n "$term" ] && [ -z "${EVSHOW_TERMHWND:-}" ] && printf '%s\n' "$out" | grep -q "window $term no longer exists"; then
      hist "terminal $term no longer exists; looking for it again: $("$W" me 2>&1 | tail -1)"
      [ "$(cut -d' ' -f1 "$D/term" 2>/dev/null)" != "$term" ] && continue
    fi
    break
  done
  local tdone; tdone=$(et); t1=""
  # shown-at = when the capture file was created (the capture starts right after the show checks pass); else process end
  if [ "$EVOS" = wsl ]; then
    if printf '%s\n' "$out" | grep -q '^shown: ' && [ -f "$capl" ]; then t1=$(TZ=America/New_York stat -c %y "$capl" | cut -d' ' -f2 | cut -c1-12); fi
  else t1=$(printf '%s\n' "$out" | sed -n 's/^shown-at //p' | head -1); fi   # win.sh says when the window was in place
  [ -n "$t1" ] || t1=$tdone
  hist "fired-by $1" "${2:+answer $2 (transcript timestamp, ET)}" "show-start $t0" "shown-at $t1 (process done $tdone)"
  [ -n "$2" ] && hist "elapsed $(secs "$2" "$t1") s (answer -> shown)"
  hist "$out" "rc $rc"
  [ "$rc" -ne 0 ] && hist "$("$W" close-cloaked "$title" 2>&1)"   # not shown: the cloaked window of this attempt is closed; the other queued items stay
  if printf '%s\n' "$out" | grep -q '^shown: '; then
    printf '%s\n' "$out" | grep '^shown: ' | cut -d' ' -f2 > "$D/current"; echo "$t1" > "$D/last-shown"
    if [ "$EVOS" = wsl ]; then [ -f "$capl" ] && { cp "$capl" "$D/shown.png"; hist "capture $D/shown.png (copy of $capl, taken after shown)"; }
    fi
  fi
  [ "$mode" = first ] && [ "$EVOS" = wsl ] && pick_gate
  echo "$rc" > "$D/done"; unlock
}

arm() {  # arm first|next <title> <oldHWND>; sets per-item state and starts the watcher on this session's transcript
  local mode=$1 title=$2 old=$3
  "$0" disarm >/dev/null 2>&1
  rm -f "$D"/{log,done,lock,started,mode,title,old,answer,pid,question-ts,gates,gatepid}; rmdir "$D/lock.d" 2>/dev/null
  if [ "$mode" = first ] || [ ! -s "$D/transcript" ]; then
    local tr; tr=$(ev_pick_transcript); [ -n "$tr" ] || { echo "no transcript found in $(ev_transcripts_dir)"; exit 1; }
    echo "$tr" > "$D/transcript"
  fi
  echo "$mode" > "$D/mode"; printf '%s' "$title" > "$D/title"; echo "$old" > "$D/old"
  echo "$(et) armed $mode '$title'" > "$D/log"; echo "$(et) armed $mode '$title'" >> "$D/history"
  nohup python3 -I "$PY" "$(cat "$D/transcript")" "$mode" "$title" "$D" >> "$D/watch.err" 2>&1 &
  echo $! > "$D/pid"
  if [ "$mode" = first ] && [ "$EVOS" = wsl ]; then $SETSID "$0" gateloop >/dev/null 2>&1 & echo $! > "$D/gatepid"
    $SETSID "$W" zlog 1800 > "$D/zlog" 2>/dev/null & echo $! > "$D/zpid"; fi   # 100 ms z-order sampler until `end`
  echo "armed $mode '$title' (watcher pid $(cat "$D/pid"), transcript $(cat "$D/transcript"), state $D)"
}

case "${1:-}" in
  arm)
    D=$(ev_state_dir create) || { echo "no session: no transcript for this cwd (set EVSHOW_STATE or run inside a Claude Code session)"; exit 1; }
    export EVSHOW_STATE="$D"; SID8=$(basename "$D" | cut -c1-8)
    shift; mode=${1:-}; shift
    case "$mode" in
      first) [ $# -ge 1 ] || { echo "usage: arm first \"<title1>\" [\"<title2>\" ...]"; exit 1; }
        rm -f "$D"/{history,queue,idx,current,last-shown,gate.png,shown.png,gate-capture,transcript,zlog,zpid}   # term (win.sh me) is kept
        printf '%s\n' "$@" > "$D/queue"; echo 1 > "$D/idx"; echo "queue: $# item(s) (session $(basename "$D"))"; arm first "$1" 0;;
      next) [ $# -ge 2 ] || { echo "usage: arm next <oldHWND> \"<title>\""; exit 1; }; [ -e "$D/queue" ] || { echo "no session: nothing armed for this session ($D)"; exit 1; }; arm next "$2" "$1";;
      *) echo "usage: arm first|next ..."; exit 1;;
    esac;;
  path)
    D=$(ev_state_dir) || { echo "no session"; exit 1; }
    case "${2:-}" in shown) if [ "$EVOS" = mac ]; then echo "no picture (macOS)"; else echo "$D/shown.png"; fi;; gate) echo "$D/gate.png";; zlog) echo "$D/zlog";; dir|"") echo "$D";; *) echo "usage: path shown|gate|zlog|dir"; exit 1;; esac;;
  noflash) D=$(ev_state_dir) || { echo "no session"; exit 1; }
    [ "$EVOS" = mac ] && { echo "no-flash: not measured (macOS)"; exit 0; }   # nothing opens before its show there: the openers only record
    python3 -I "$T/evshow_noflash.py" "$D";;
  gateloop)  # captures the screen every ~2.5 s until the answer (30 min at most); rotates 4 files; records finish time (ET) + path
    D=$(ev_state_dir); export EVSHOW_STATE="$D"; SID8=$(basename "$D" | cut -c1-8)
    # also stops when the session's watcher is gone or after 30 min: an unanswered question once left three loops capturing for a day
    i=0; t0=$SECONDS; wp=$(cat "$D/pid" 2>/dev/null)
    while [ ! -e "$D/answer" ] && [ ! -e "$D/done" ] && [ $((SECONDS - t0)) -lt 1800 ] && { [ -z "$wp" ] || kill -0 "$wp" 2>/dev/null; }; do
      p=$("$CAP" "evshow-gate-$SID8-$((i % 4))") || { sleep 1; continue; }
      echo "$(et) $p" >> "$D/gates"; i=$((i+1)); sleep 1
    done;;
  fired) D=$(ev_state_dir); export EVSHOW_STATE="$D"; SID8=$(basename "$D" | cut -c1-8); need_session; fire watcher "${2:-}";;      # called by the watcher
  wait)
    D=$(ev_state_dir) || D=""; need_session; export EVSHOW_STATE="$D"; SID8=$(basename "$D" | cut -c1-8)
    to=${2:-8}; t=$(et); n=0
    while [ ! -e "$D/done" ] && [ $n -lt $((to*10)) ]; do
      sleep 0.1; n=$((n+1))
      if [ $n -ge 15 ] && [ ! -e "$D/done" ]; then fire "wait-fallback (watcher did not fire by $t)" "$(cat "$D/answer" 2>/dev/null)"; fi
    done
    echo "wait-called $t (session $(basename "$D"))"; cat "$D/log" 2>/dev/null
    # a show that started but is still running (Windows was slow to start the helper: 78 s seen once) is waited for, up to 100 s in all;
    # reopening the item now would leave two windows and the first would still show itself later
    if [ ! -e "$D/done" ] && [ -e "$D/started" ]; then
      echo "wait: show started $(cat "$D/started") is still running after ${to}s ($SLOW); waiting up to ${EVSHOW_SLOW_S:-100}s in all"
      while [ ! -e "$D/done" ] && [ $n -lt $((${EVSHOW_SLOW_S:-100}*10)) ]; do sleep 0.1; n=$((n+1)); done
      [ -e "$D/done" ] || { echo "not shown: show started $(cat "$D/started") did not finish within ${EVSHOW_SLOW_S:-100}s ($SLOW2)"; exit 1; }
      tail -n +2 "$D/log" 2>/dev/null
    fi
    [ -e "$D/done" ] || { echo "not shown: nothing fired within ${to}s"; exit 1; }
    rc=$(cat "$D/done")
    if grep -q '^shown: ' "$D/log"; then
      cur=$(cat "$D/current"); idx=$(cat "$D/idx" 2>/dev/null || echo 0); n=$(wc -l < "$D/queue" 2>/dev/null || echo 0); n=$((n + 0))
      [ -s "$D/term" ] && echo "terminal (saved fginfo): $(cat "$D/term")"
      if [ "$idx" -gt 0 ] && [ "$idx" -lt "$n" ]; then
        nxt=$(sed -n "$((idx+1))p" "$D/queue"); echo $((idx+1)) > "$D/idx"
        arm next "$nxt" "$cur"; echo "item $idx of $n shown ($IDW $cur); next item $((idx+1)) armed: on the answer it closes $cur and shows '$nxt'. Ask this item's question NOW (no capture read)."
      else
        if [ -s "$D/transcript" ]; then  # watch only for the last item's question so its shown -> question line is logged too
          nohup python3 -I "$PY" "$(cat "$D/transcript")" last "" "$D" >> "$D/watch.err" 2>&1 &
          echo $! > "$D/pid"
        fi
        echo "item $idx of $n shown ($IDW $cur); LAST item: ask its question NOW; after its answer run: evshow.sh end"
      fi
      exit 0
    fi
    exit "${rc:-1}";;
  end)
    D=$(ev_state_dir) || D=""; need_session; export EVSHOW_STATE="$D"
    "$0" disarm >/dev/null 2>&1
    cur=$(cat "$D/current" 2>/dev/null); [ -n "$cur" ] && { "$W" untop "$cur"; "$W" close "$cur"; rm -f "$D/current"; }
    [ -e "$D/zpid" ] && { kill "$(cat "$D/zpid")" 2>/dev/null; pkill -P "$(cat "$D/zpid")" 2>/dev/null; rm -f "$D/zpid"; }
    "$W" close-cloaked   # a cloaked (never shown) window is never left behind
    if [ "$EVOS" = mac ]; then echo "now unchanged"   # the terminal was never moved
    elif [ -s "$D/term" ]; then read -r h l t w ht mx < "$D/term"; echo "saved $h $l $t $w $ht $mx"; "$W" setwin "$h" "$l" "$t" "$w" "$ht" "$mx"; fi
    [ "$EVOS" = mac ] || sleep 1   # the moved terminal settles; on a Mac nothing was moved
    echo "list-topmost:"; "$W" list-topmost; echo "ended $(et)" >> "$D/history"; rm -f "$D/mode";;
  disarm)
    D=$(ev_state_dir) || { echo "no session"; exit 1; }
    [ -e "$D/pid" ] && { kill "$(cat "$D/pid")" 2>/dev/null; rm -f "$D/pid"; }
    [ -e "$D/gatepid" ] && { kill -- -"$(cat "$D/gatepid")" 2>/dev/null; pkill -P "$(cat "$D/gatepid")" 2>/dev/null; rm -f "$D/gatepid"; }
    echo "disarmed ($(basename "$D"))";;
  status) D=$(ev_state_dir) || { echo "no session"; exit 1; }; echo "state $D"; ls -la "$D"; cat "$D/log" 2>/dev/null;;
  history) D=$(ev_state_dir) || { echo "no session"; exit 1; }; cat "$D/history" 2>/dev/null;;
  *) sed -n '2,26p' "$0"; exit 1;;
esac
