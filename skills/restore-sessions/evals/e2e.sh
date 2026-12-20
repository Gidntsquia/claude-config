#!/usr/bin/env bash
# End-to-end test of /restore-sessions on a PRIVATE tmux server (tmux -L rs-e2e): never the user's.
# Uses four real throwaway Claude sessions (haiku, one-word replies) so `claude --resume` really runs.
#   e2e.sh prep DIR   create the sessions and accept folder trust (four tiny haiku calls):
#                       alpha  worker   duo/          two sessions in one git repo
#                       beta   planner  duo/
#                       gamma  worker   solo/plans/   started in a plans/ folder
#                       delta  -        delta/        cut off in the middle of a task
#   e2e.sh run DIR    as if a stop hit at 2026-10-15 04:56:11 ET, each session with a process file left behind: find ->
#                     plan -> apply; then, as a user would, type into alpha's box (it was cut off mid-task too), start
#                     another Claude in beta's pane and end gamma; then verify. Checks the closing lines.
#   e2e.sh skill DIR  the same four sessions; a real Claude in pane 0:1.1 of the server is given /restore-sessions.
#                     Checks its reply, that it asked nothing, its own pane and the number of panes.
#   e2e.sh ask DIR    nine made-up sessions; checks that the skill asks one question that lists them, and answers No.
#   e2e.sh clean DIR  end the private test servers, and the Windows Terminal windows of a run with RS_NO_WT= (empty).
#   e2e.sh remove DIR clean, then delete DIR and the transcripts of the sessions in it: else the user's next restore
#                     offers them as recent ones.
# No Windows Terminal window opens unless RS_NO_WT is set and empty. RS_E2E_MODEL: the driving model (sonnet).
set -uo pipefail

SERVER=rs-e2e
TRUST_SERVER=rs-e2e-prep
STOP='2026-10-15 04:56:11'
NAMES=(alpha beta gamma delta)
evals="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
scripts="$evals/../scripts"
win_sh="$HOME/.claude/local-tools/win.sh"
export RS_NO_WT="${RS_NO_WT-1}"
work=""
out=""
passed=0
failed=0

usage() {
  awk 'NR > 1 && !/^#/ { exit } NR > 1 { sub(/^# ?/, ""); print }' "$0"
  exit 2
}

stop() {
  echo "$1"
  exit 2
}

on_server() { tmux -L "$SERVER" "$@"; }

# A server started from a Claude session would hand that session's variables to the Claudes in it.
start_server() {
  env -i HOME="$HOME" PATH="$PATH" USER="${USER:-}" SHELL="${SHELL:-/bin/bash}" LANG="${LANG:-C.UTF-8}" \
    TERM=xterm-256color RS_TMUX_L="$SERVER" RS_PROJECTS="$work/projects" RS_SESSIONS="$work/sessions" \
    RS_NO_WT="$RS_NO_WT" tmux -L "$1" new-session -d -s "$2" -x 200 -y 50 -c "$HOME"
}

end_server() {
  local pid
  case "$1" in
    rs-e2e*) ;;
    *) stop "refusing to end tmux server $1" ;;
  esac
  pid=$(tmux -L "$1" display -p '#{pid}' 2> /dev/null) && [ -n "$pid" ] && kill "$pid" &&
    echo "ended test server $1 (pid $pid)"
}

# check <what it shows> <command...>
check() {
  local what="$1"
  shift
  if "$@"; then
    echo "PASS $what"
    passed=$((passed + 1))
  else
    echo "FAIL $what"
    failed=$((failed + 1))
  fi
}

summary() {
  echo "passed $passed, failed $failed"
  [ "$failed" = 0 ]
}

folder_of() {
  case "$1" in
    alpha | beta) echo "$work/duo" ;;
    gamma) echo "$work/solo/plans" ;;
    *) echo "$work/$1" ;;
  esac
}

# ---------------------------------------------------------------------------- prep

# wait_until <seconds> <server> <pane> <words>: until the pane shows them; fails when it does not in time
wait_until() {
  for _ in $(seq 1 "$(($1 * 5))"); do
    grep -q "$4" <<< "$(tmux -L "$2" capture-pane -p -t "$3")" && return
    sleep 0.2
  done
  return 1
}

# create_session <name> <agent, or "">
create_session() {
  local name="$1" agent="$2" id
  id=$(cd "$(folder_of "$name")" && claude -p --model haiku ${agent:+--agent "$agent"} --output-format json \
    --max-budget-usd 0.50 --max-turns 15 \
    "Reply with exactly: ok" < /dev/null | jq -er .session_id) || stop "no session $name: claude failed"
  printf '%s\t%s\t%s\n' "$name" "$id" "$agent" >> "$work/ids.tsv"
  cp "$(transcript_of "$name")" "$work/pristine/$id.jsonl"
  echo "$name $id agent=${agent:-none}"
}

# Two Ctrl-C in a row end Claude; it misses them while it is still starting.
# back_at_shell <server> <pane>
back_at_shell() {
  for _ in $(seq 1 15); do
    tmux -L "$1" send-keys -t "$2" C-c
    sleep 0.3
    tmux -L "$1" send-keys -t "$2" C-c
    sleep 1
    [ "$(tmux -L "$1" display -p -t "$2" '#{pane_current_command}')" != bash ] || return 0
  done
  return 1
}

accept_trust() {
  local name="$1"
  tmux -L "$TRUST_SERVER" send-keys -t t "cd '$(folder_of "$name")' && claude" Enter
  wait_until 30 "$TRUST_SERVER" t 'rust this \|^❯' || stop "$name: claude did not start"
  if grep -q 'rust this ' <<< "$(tmux -L "$TRUST_SERVER" capture-pane -p -t t)"; then
    for _ in 1 2 3 4 5; do # the question takes no keys yet when it has just been drawn
      ! grep -q '❯ Yes' <<< "$(tmux -L "$TRUST_SERVER" capture-pane -p -t t)" || break
      sleep 1
      tmux -L "$TRUST_SERVER" send-keys -t t Down
      sleep 0.3
    done
    tmux -L "$TRUST_SERVER" send-keys -t t Enter
    wait_until 30 "$TRUST_SERVER" t '^❯' || stop "$name: no prompt after the trust question"
  fi
  back_at_shell "$TRUST_SERVER" t || stop "$name: claude did not end"
  echo "$name: trusted"
}

prep() {
  local name
  mkdir -p "$work/duo" "$work/solo/plans" "$work/delta" "$work/pristine"
  git -C "$work/duo" init -q
  git -C "$work/solo" init -q
  if [ "$(grep -c . "$work/ids.tsv" 2> /dev/null)" != 4 ]; then # an earlier prep got this far
    : > "$work/ids.tsv"
    create_session alpha worker
    create_session beta planner
    create_session gamma worker
    create_session delta ""
  fi
  start_server "$TRUST_SERVER" t
  for name in alpha gamma delta; do accept_trust "$name"; done
  end_server "$TRUST_SERVER"
}

# ---------------------------------------------------------------------------- the machine after the stop

id_of() { awk -v name="$1" '$1 == name { print $2 }' "$work/ids.tsv"; }
transcript_of() { find "$HOME/.claude/projects" -mindepth 2 -maxdepth 2 -name "$(id_of "$1").jsonl" | head -1; }

# cut_off: the transcript on stdin with one more prompt, as when the stop came before its answer
cut_off() {
  jq -c -s '(map(select(.type == "user"))[0]) as $prompt | (map(select(.type == "assistant"))[-1].uuid) as $last | .[],
    ($prompt | .parentUuid = $last | .uuid = "00000000-0000-4000-8000-00000000000c" |
      .message.content = "Reply with exactly: fine")'
}

# lay_down <name>: its transcript as it was at the stop, where Claude looks and where find-sessions does, and the
# process file it left behind. Made with claude -p, but it stands for an interactive session that was idle for hours.
lay_down() {
  local name="$1" id target number pid
  id=$(id_of "$name")
  target="$work/projects/$(basename "$(dirname "$(transcript_of "$name")")")"
  mkdir -p "$target"
  case "$name" in
    alpha | delta) cut_off < "$work/pristine/$id.jsonl" ;;
    *) cat "$work/pristine/$id.jsonl" ;;
  esac | sed 's/"entrypoint":"sdk-cli"/"entrypoint":"cli"/g' > "$target/$id.jsonl"
  cp "$target/$id.jsonl" "$(transcript_of "$name")"
  number=$(find "$work/sessions" -name '*.json' | wc -l)
  touch -d "2026-10-15T01:0$number:00-04:00" "$target/$id.jsonl" # in the order of NAMES
  pid=$((4194305 + number))                                      # above Linux's highest pid: nobody has it
  printf '{"pid":%d,"procStart":"1","sessionId":"%s","kind":"interactive","entrypoint":"cli","status":"busy"}\n' \
    "$pid" "$id" > "$work/sessions/$pid.json"
  touch -d "2026-10-15T04:40:00-04:00" "$work/sessions/$pid.json"
}

empty_machine() {
  ! on_server has-session 2> /dev/null || stop "test server $SERVER is still there: run 'e2e.sh clean $work' first"
  rm -rf "${work:?}/projects" "${work:?}/sessions" "${out:?}"
  mkdir -p "$work/projects" "$work/sessions" "$out"
}

# Session 0 with four panes, as a terminal opens it.
build_server() {
  local pane
  start_server "$SERVER" 0
  for _ in 1 2 3; do on_server split-window -d -t 0:1 -c "$HOME"; done
  on_server select-layout -t 0:1 tiled
  for pane in 1 2 3 4; do wait_until 10 "$SERVER" "0:1.$pane" '[^ ]' || stop "no shell in pane 0:1.$pane"; done
  sleep 1 # a shell that still runs its start files counts as busy
}

set_up() {
  local name
  [ -s "$work/ids.tsv" ] || stop "run 'e2e.sh prep $work' first"
  empty_machine
  for name in "${NAMES[@]}"; do lay_down "$name"; done
  build_server
}

# ---------------------------------------------------------------------------- what both runs check

pane_of() { # pane_of <name>: where the plan's session is now
  awk -F'\t' -v id="$(id_of "$1")" 'NR == FNR { if ($5 == id) key = $4; next } $1 == key { print $2 }' \
    "$out/plan.tsv" "$out/panes-final.tsv"
}

all_four_are_planned() {
  local name
  for name in "${NAMES[@]}"; do grep -q "$(id_of "$name")" "$out/plan.tsv" || return; done
}

at_most_four_panes() {
  local windows
  windows=$(on_server list-windows -a -F '#{session_name}:#{window_index} #{window_panes}')
  echo "$windows"
  awk '$2 > 4 { bad = 1 } END { exit bad }' <<< "$windows"
}

continue_turns() { grep -c '"type":"user".*"content":"Continue"' "$(transcript_of "$1")"; }
was_continued() { [ "$(continue_turns "$1")" = 1 ]; }
was_not_continued() { [ "$(continue_turns "$1")" = 0 ]; }

nothing_is_closed() {
  local word="kill" # apart from the rest, so that this file does not match
  ! grep -rnE "$word-(server|session|pane|window)" "$evals/.."
}

# ---------------------------------------------------------------------------- run

closing_is() { [ "$(cat "$out/closing.txt")" = "$1" ]; }

run() {
  set_up
  export RS_TMUX_L=$SERVER RS_PROJECTS="$work/projects" RS_SESSIONS="$work/sessions"
  echo "== find-sessions, plan, apply"
  "$scripts/find-sessions.sh" "$STOP" | tee "$out/candidates.tsv" | cut -f1-6,9
  "$scripts/plan.sh" --candidates "$out/candidates.tsv" --out "$out"
  "$scripts/apply.sh" "$out"

  echo "== the user in alpha's, beta's and gamma's panes"
  local alpha beta gamma
  alpha=$(pane_of alpha) beta=$(pane_of beta) gamma=$(pane_of gamma)
  wait_until 30 "$SERVER" "$alpha" '^❯' || stop "alpha did not start"
  on_server send-keys -t "$alpha" "half a thought"
  back_at_shell "$SERVER" "$beta" || stop "beta did not end"
  on_server send-keys -t "$beta" "claude --agent worker --name newcomer --max-budget-usd 0.50 --max-turns 15" Enter
  wait_until 30 "$SERVER" "$beta" '^❯' || stop "the other Claude did not start"
  back_at_shell "$SERVER" "$gamma" || stop "gamma did not end"

  echo "== verify"
  "$scripts/verify.sh" "$out" | tee "$out/closing.txt"

  echo "== checks"
  check "two sessions of one repo, one from plans/ and the fourth are all in the plan" all_four_are_planned
  check "no window has more than 4 panes" at_most_four_panes
  check "text in alpha's box: a plain line. beta: now newcomer. gamma: not back. delta: continued. Nothing else" \
    closing_is "duo worker → $(place "$alpha")
duo planner → $(place "$beta"), now newcomer
delta claude → $(place "$(pane_of delta)"), continued
not back: solo worker (the pane is at a shell prompt)"
  check "delta's transcript has one new Continue" was_continued delta
  check "alpha's has none: its box held text" was_not_continued alpha
  check "alpha's text is still there" wait_until 1 "$SERVER" "$alpha" '^❯.half a thought'
  [ -n "$RS_NO_WT" ] || check "Windows Terminal window attached to new session 1" session_1_has_a_window
  check "no tmux command that closes something in the skill's folder" nothing_is_closed
  summary
}

place() { on_server display -p -t "$1" '#{session_name}:#{window_index}.#{pane_index}'; }

session_1_has_a_window() { grep -q "frontmost" "$out/wt.tsv" && [ -n "$(on_server list-clients -t 1)" ]; }

# ---------------------------------------------------------------------------- skill

# drive <words>: a Claude in pane 0:1.1, where the user types, with the skill's command typed into it
drive() {
  on_server send-keys -t 0:1.1 "cd '$work/duo' && claude --model ${RS_E2E_MODEL:-sonnet} --permission-mode auto" Enter
  wait_until 30 "$SERVER" 0:1.1 '^❯' || stop "the driving claude did not start"
  on_server display -p -t 0:1.1 '#{pane_id}' > "$out/own-pane.txt"
  on_server send-keys -t 0:1.1 "$1"
  sleep 1
  on_server send-keys -t 0:1.1 Enter
}

driver_transcript() { grep -l '<command-name>/restore-sessions' "$HOME/.claude/projects/${work//[^A-Za-z0-9]/-}-duo/"*.jsonl | xargs ls -t | head -1; }
driver_entry() { jq -r "$1" "$(driver_transcript)" 2> /dev/null; }

wait_for_turn_end() {
  for _ in $(seq 1 360); do
    [ -z "$(driver_entry 'select(.subtype == "turn_duration") | .subtype')" ] || return 0
    sleep 0.5
  done
  return 1
}

own_pane_is_first() { [ "$(place "$(cat "$out/own-pane.txt")")" = 0:1.1 ]; }
asked() { [ "$(driver_entry 'select(.type == "assistant") | .message.content[] | select(.name == "AskUserQuestion") | .id' | sort -u | grep -c .)" = "$1" ]; }

# The reply: `stop at`, one line for each of the four, and no other (nothing was recent, nothing was left out).
reply_is_the_lines() {
  local reply="$out/reply.txt"
  driver_entry 'select(.type == "assistant") | .message.content[] | select(.type == "text") | .text' > "$reply"
  cat "$reply"
  [ "$(grep -c . "$reply")" = 5 ] && [ "$(grep -c ' → [01]:1\.[1-4]' "$reply")" = 4 ] &&
    [ "$(head -1 "$reply")" = "stop at Thu 2026-10-15 04:56:11 EDT" ]
}

drive_skill() {
  set_up
  drive "/restore-sessions $STOP"
  wait_for_turn_end || stop "the driving claude is not done after 3 min"
  check "the reply is the stop line and one line per session" reply_is_the_lines
  check "it asked nothing" asked 0
  check "the pane it was typed in is still 0:1.1" own_pane_is_first
  check "no window has more than 4 panes" at_most_four_panes
  check "delta and alpha, cut off mid-task, were told to continue" eval "was_continued delta && was_continued alpha"
  summary
}

drive_question() {
  local n
  empty_machine
  for n in 1 2 3 4 5 6 7 8 9; do
    python3 "$evals/../../../test/fixtures/restore-sessions/mksession.py" "$work/projects" \
      "$n$n$n$n$n$n$n$n-0000-4000-8000-000000000001" "$work/nine/p$n" "2026-10-15 04:56:08"
  done
  build_server
  drive "/restore-sessions $STOP"
  wait_until 120 "$SERVER" 0:1.1 'Change something' || stop "no question after 2 min"
  on_server capture-pane -p -t 0:1.1 | tee "$out/question.txt"
  for n in 1 2 3 4 5 6 7 8 9; do check "p$n is listed" grep -q "p$n worker" "$out/question.txt"; done
  check "nothing was opened before the answer" eval '[ "$(on_server list-panes -a | wc -l)" = 4 ]'
  on_server send-keys -t 0:1.1 3
  wait_for_turn_end || stop "the driving claude is not done after 3 min"
  check "it asked once" asked 1
  summary
}

# ---------------------------------------------------------------------------- clean

clean() {
  local handle
  end_server "$SERVER"
  for handle in $(cut -f3 "$out/wt.tsv" 2> /dev/null); do
    if "$win_sh" close "$handle"; then echo "closed window $handle"; else echo "window $handle already closed"; fi
  done
}

remove() {
  clean
  [ -s "$work/ids.tsv" ] || stop "$work is no folder of this test"
  rm -rf "$HOME/.claude/projects/${work//[^A-Za-z0-9]/-}"-{duo,solo-plans,delta} "${work:?}"
}

main() {
  [ $# -eq 2 ] || usage
  mkdir -p "$2"
  work="$(realpath "$2")"
  out="$work/out"
  case "$1" in
    prep) prep ;;
    run) run ;;
    skill) drive_skill ;;
    ask) drive_question ;;
    clean) clean ;;
    remove) remove ;;
    *) usage ;;
  esac
}

main "$@"
