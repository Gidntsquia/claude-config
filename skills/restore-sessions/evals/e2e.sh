#!/usr/bin/env bash
# End-to-end test of /restore-sessions' scripts on a PRIVATE tmux server (tmux -L rs-e2e): never the user's.
# Uses four real throwaway Claude sessions (haiku, one-word replies) so `claude --resume` really runs.
#   e2e.sh prep DIR   create the four sessions in DIR/{alpha,beta,gamma,delta} and accept folder trust for each
#                     (costs four tiny haiku calls; trust is accepted in a separate private server rs-e2e-prep)
#   e2e.sh run DIR    copy their transcripts into DIR/projects as if a stop hit at 2026-10-15 04:56:11 ET, build
#                     session 0 like tmux-quad (4 panes) with delta already resumed in pane 2, then run find-sessions
#                     -> plan (with and without "drop beta") -> apply -> verify and check the result. Session 1 does
#                     not exist, so a Windows Terminal window opens attached to it.
#   e2e.sh skill DIR  same setup, then start an interactive claude (private server rs-e2e-drv) with RS_TMUX_L=rs-e2e
#                     and RS_PROJECTS=DIR/projects and type "/restore-sessions 2026-10-15 04:56:11" into it; answer it
#                     by hand
#   e2e.sh clean DIR  close that Windows Terminal window and end the private test servers.
set -uo pipefail

SERVER=rs-e2e
TRUST_SERVER=rs-e2e-prep
DRIVER_SERVER=rs-e2e-drv
NAMES=(alpha beta gamma delta)
evals="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
scripts="$evals/../scripts"
win_sh="$HOME/.claude/local-tools/win.sh"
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

end_server() {
  local pid
  case "$1" in
    rs-e2e*) ;;
    *) stop "refusing to end tmux server $1" ;;
  esac
  pid=$(tmux -L "$1" display -p '#{pid}') && [ -n "$pid" ] && kill "$pid" && echo "ended test server $1 (pid $pid)"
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
  mkdir -p "$work/$name"
  id=$(cd "$work/$name" && claude -p --model haiku ${agent:+--agent "$agent"} --output-format json \
    --max-budget-usd 0.50 --max-turns 15 \
    "Reply with exactly: ok" | jq -er .session_id) || stop "no session $name: claude failed"
  printf '%s\t%s\t%s\n' "$name" "$id" "$agent" >> "$work/ids.tsv"
  echo "$name $id agent=${agent:-none}"
}

# Two Ctrl-C in a row end Claude; it misses them while it is still starting.
back_at_shell() {
  for _ in $(seq 1 15); do
    tmux -L "$TRUST_SERVER" send-keys -t t C-c
    sleep 0.3
    tmux -L "$TRUST_SERVER" send-keys -t t C-c
    sleep 1
    [ "$(tmux -L "$TRUST_SERVER" display -p -t t '#{pane_current_command}')" != bash ] || return 0
  done
  return 1
}

accept_trust() {
  local name="$1"
  tmux -L "$TRUST_SERVER" send-keys -t t "cd '$work/$name' && claude" Enter
  wait_until 30 "$TRUST_SERVER" t 'trust this folder\|^❯' || stop "$name: claude did not start"
  if grep -q 'trust this folder' <<< "$(tmux -L "$TRUST_SERVER" capture-pane -p -t t)"; then
    tmux -L "$TRUST_SERVER" send-keys -t t Down Enter
    wait_until 30 "$TRUST_SERVER" t '^❯' || stop "$name: no prompt after the trust question"
  fi
  back_at_shell || stop "$name: claude did not end"
  echo "$name: trusted"
}

prep() {
  local name
  : > "$work/ids.tsv"
  create_session alpha worker
  create_session beta ""
  create_session gamma planner
  create_session delta worker
  tmux -L "$TRUST_SERVER" new-session -d -s t -x 200 -y 50
  for name in "${NAMES[@]}"; do accept_trust "$name"; done
  end_server "$TRUST_SERVER"
}

# ---------------------------------------------------------------------------- the machine after the stop

id_of() { awk -v name="$1" '$1 == name { print $2 }' "$work/ids.tsv"; }

# copy_transcript <name> <seconds>: as last written at 04:56:0<seconds>. Made with claude -p, but it stands for an
# interactive session: plan.sh leaves headless (sdk-*) runs out.
copy_transcript() {
  local id source target
  id=$(id_of "$1")
  source=$(find "$HOME/.claude/projects" -mindepth 2 -maxdepth 2 -name "$id.jsonl" | head -1)
  target="$work/projects/$(basename "$(dirname "$source")")"
  mkdir -p "$target"
  sed 's/"entrypoint":"sdk-cli"/"entrypoint":"cli"/g' "$source" > "$target/$id.jsonl"
  touch -d "2026-10-15T04:56:0$2-04:00" "$target/$id.jsonl"
}

# Session 0 with four panes; delta already runs in the second one.
build_server() {
  on_server new-session -d -s 0 -c "$HOME" -x 200 -y 50
  for _ in 1 2 3; do on_server split-window -d -t 0:1 -c "$HOME"; done
  on_server select-layout -t 0:1 tiled
  on_server send-keys -t 0:1.2 "cd '$work/delta' && claude --resume $(id_of delta)" Enter
  wait_until 30 "$SERVER" 0:1.2 '^❯' || stop "delta did not start"
  on_server list-panes -a -F '#{session_name}:#{window_index}.#{pane_index} #{pane_id}' > "$out/before-ids.txt"
  echo "== before"
  on_server list-panes -a -F '#{session_name}:#{window_index}.#{pane_index} #{pane_current_command}'
}

set_up() {
  local second=0 name
  [ -s "$work/ids.tsv" ] || stop "run 'e2e.sh prep $work' first"
  ! on_server has-session -t 0 2> /dev/null || stop "test server $SERVER already has session 0: run 'e2e.sh clean $work' first"
  rm -rf "${work:?}/projects" "${out:?}"
  mkdir -p "$work/projects" "$out"
  for name in "${NAMES[@]}"; do
    second=$((second + 1))
    copy_transcript "$name" "$second"
  done
  build_server
}

# ---------------------------------------------------------------------------- skill

drive_skill() {
  ! tmux -L "$DRIVER_SERVER" has-session -t d 2> /dev/null || stop "$DRIVER_SERVER already running: clean first"
  set_up
  tmux -L "$DRIVER_SERVER" new-session -d -s d -x 220 -y 60 -c "$work/alpha" \
    "env RS_TMUX_L=$SERVER RS_PROJECTS='$work/projects' claude --model sonnet; exec bash"
  wait_until 30 "$DRIVER_SERVER" d '^❯' || stop "the driving claude did not start"
  tmux -L "$DRIVER_SERVER" send-keys -t d "/restore-sessions 2026-10-15 04:56:11"
  sleep 1
  tmux -L "$DRIVER_SERVER" send-keys -t d Enter
  echo "driver: tmux -L $DRIVER_SERVER attach -t d   (answer the question there, or with send-keys)"
}

# ---------------------------------------------------------------------------- run: the checks

beta_is_dropped() {
  local beta
  beta=$(id_of beta)
  ! grep -q "| $beta |" "$out/plan-dropped.md" && grep -q "${beta:0:8} .*dropped by user" "$out/plan-dropped.md"
}

delta_is_skipped() {
  local delta
  delta=$(id_of delta)
  grep -q "${delta:0:8} .*already running" "$out/plan.md"
}

delta_is_left_alone() {
  local pane
  pane=$(awk '$1 == "0:1.2" { print $2 }' "$out/before-ids.txt")
  ! grep -q "send-keys -t $pane " "$out/actions.log"
}

old_panes_are_there() {
  local pane
  while read -r _ pane; do
    on_server display -p -t "$pane" '#{pane_id}' > /dev/null || return
  done < "$out/before-ids.txt"
}

session_0_is_filled() {
  local panes
  panes=$(on_server list-panes -t '=0:' -F '#{pane_index} #{pane_current_command}')
  echo "$panes"
  [ "${panes//$'\n'/ }" = "1 terminal-pet 2 claude 3 claude 4 claude" ]
}

pets_differ() {
  local pid pets
  pets=$(
    for pid in $(on_server list-panes -a -F '#{pane_pid}' | sort -u); do
      ps -o args= --ppid "$pid"
    done | grep '^terminal-pet'
  )
  echo "$pets"
  [ "$(wc -l <<< "$pets")" = 2 ] && [ "$(sort -u <<< "$pets" | wc -l)" = 2 ]
}

# The pane of a session shows the one line that resumed it, and an empty Claude prompt.
is_resumed() {
  local name="$1" id key pane shell_screen screen
  id=$(id_of "$name")
  key=$(awk -F'\t' -v id="$id" '$5 == id { print $4 }' "$out/plan.tsv")
  pane=$(awk -F'\t' -v key="$key" '$1 == key { print $2 }' "$out/panes-final.tsv")
  shell_screen=$(on_server capture-pane -a -p -J -t "$pane")
  # a resize cut the live one: use the copy of apply.sh
  grep -qF "claude --resume $id" <<< "$shell_screen" || shell_screen=$(cat "$out/sent-${pane#%}.txt")
  screen=$(on_server capture-pane -p -J -t "$pane" | sed 's/\xc2\xa0/ /g') # Claude pads its prompt with no-break spaces
  shell_screen=$(grep -v '^ *$' <<< "$shell_screen")
  echo "$name shell screen:"
  sed 's/^/    /' <<< "$shell_screen"
  [ "$(grep -c "claude --resume" <<< "$shell_screen")" = 1 ] &&
    grep -qF "cd '$work/$name' && claude --resume $id" <<< "${shell_screen##*$'\n'}" &&
    grep -qx '❯ *' <<< "$screen"
}

five_lines_were_typed() { [ "$(grep -c 'send-keys' "$out/actions.log")" = 5 ]; }

session_1_has_a_window() {
  cut -f4 "$out/wt.tsv"
  grep -q "frontmost" "$out/wt.tsv" && [ -n "$(on_server list-clients -t 1)" ]
}

nothing_is_closed() {
  local word="kill" # apart from the rest, so that this file does not match
  ! grep -rnE "$word-(server|session|pane|window)" "$evals/.."
}

run() {
  local beta name
  set_up
  export RS_TMUX_L=$SERVER
  beta=$(id_of beta)
  echo "== find-sessions"
  "$scripts/find-sessions.sh" '2026-10-15 04:56:11' "$work/projects" | tee "$out/candidates.tsv" | cut -f1-7
  echo "== plan with: drop ${beta:0:8}"
  "$scripts/plan.sh" --candidates "$out/candidates.tsv" --out "$out/dropped" --fix "drop ${beta:0:8}" | tee "$out/plan-dropped.md"
  echo "== plan (accepted as proposed)"
  "$scripts/plan.sh" --candidates "$out/candidates.tsv" --out "$out" | tee "$out/plan.md"
  echo "== apply"
  "$scripts/apply.sh" "$out"
  echo "== verify"
  "$scripts/verify.sh" "$out"

  echo "== checks"
  check "'drop <id>' removes that row and lists it as dropped by user" beta_is_dropped
  check "delta listed as already running" delta_is_skipped
  check "nothing sent to the pane already running delta" delta_is_left_alone
  check "every pane that was there is still there" old_panes_are_there
  check "session 0: pane 1 terminal-pet, panes 2-4 claude" session_0_is_filled
  check "two windows, two different pets" pets_differ
  for name in alpha beta gamma; do
    check "$name pane shows the one resume line and an empty Claude prompt" is_resumed "$name"
  done
  check "exactly 5 send-keys (2 pets and 3 resumes)" five_lines_were_typed
  check "Windows Terminal window attached to new session 1" session_1_has_a_window
  check "no tmux command that closes something in the skill's folder" nothing_is_closed
  echo "passed $passed, failed $failed"
  [ "$failed" = 0 ]
}

# ---------------------------------------------------------------------------- clean

# The handles of the windows opened on the test server: by `run`, and by a driven skill in its own folder.
test_windows() {
  local windows
  [ ! -f "$out/wt.tsv" ] || cut -f3 "$out/wt.tsv"
  for windows in "$HOME"/.cache/restore-sessions/*/wt.tsv; do
    [ -f "$windows" ] && grep -q "$SERVER" "${windows%/*}/actions.log" && cut -f3 "$windows"
  done
}

clean() {
  local handles handle
  handles=$(test_windows)
  end_server "$SERVER"
  ! tmux -L "$DRIVER_SERVER" has-session 2> /dev/null || end_server "$DRIVER_SERVER"
  sleep 2
  for handle in $handles; do
    "$win_sh" reg "$handle" "restored" # a driven skill's session may have opened it: win.sh closes only its own
    if "$win_sh" close "$handle"; then echo "closed window $handle"; else echo "window $handle already closed"; fi
  done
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
    clean) clean ;;
    *) usage ;;
  esac
}

main "$@"
