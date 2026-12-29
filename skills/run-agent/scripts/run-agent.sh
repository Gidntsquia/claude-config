#!/usr/bin/env bash
# run-agent.sh: start `claude --agent <agent> ["<prompt>"] [flags]` in this tmux pane, in a new window, or at a time.
# `--help` lists the calls. The words of a typed /run-agent are read by parse.py, its questions asked by launch.py.
# The new session is named `<agent>: <folder> (<model>)`, after the folder it starts in (startdir.py).
set -euo pipefail

HERE="${BASH_SOURCE[0]%/*}"
[ "$HERE" != "${BASH_SOURCE[0]}" ] || HERE=. # started as `bash run-agent.sh` in this folder
HERE="$(cd "$HERE" && pwd)"
# shellcheck source=skills/run-agent/scripts/common.sh
. "$HERE/common.sh"
# shellcheck source=skills/run-agent/scripts/folders.sh
. "$HERE/folders.sh"
# shellcheck source=skills/run-agent/scripts/panes.sh
. "$HERE/panes.sh"
# shellcheck source=skills/run-agent/scripts/scheduled.sh
. "$HERE/scheduled.sh"

USAGE='usage: run-agent.sh <agent> [prompt] [--cwd|-C <dir>] [--target split|window] [--at <epoch> [--at-text <text>] [--window] [--until <epoch>]] [-- claude flags...]
       run-agent.sh --parse '\''<raw arguments>'\'' | --dry-run <run args> | --jobs | --cancel [id] | --resolve <dir> | --list | --help
       run-agent.sh --handoff <agent> [prompt] [-- claude flags...]  < "Done / In progress / Next" text
  adds --name "<agent>: <folder> (<model>)" to the claude command unless --name/-n is among the flags
  --parse <raw>          parse a loosely typed /run-agent argument string into one JSON block (parse.py)
  --at <epoch>           do not run now: write ~/.claude/run-agent/jobs/<id>.json and start a detached runner
                         that respawns this pane into the command at that time; --at-text keeps the words typed,
                         --window marks a usage-window run (re-fetched at fire time), --until <epoch> skips the
                         run when the window reset is later than that; --need-tmux refuses to schedule outside
                         tmux (exit 1, "not scheduled — not in tmux") and ends every outcome with a ready-made
                         "Relaunch: ..." line; used by the worker at the usage limit
  --target split|window  open in a brand-new tmux window instead of replacing this pane (both words do the same)
  --ignored <text>       a model/effort the parse dropped; the printed line ends "ignored: <text>". A --model or
                         --effort value after -- that claude would refuse (not fable/opus/sonnet/haiku, a full
                         claude-... id, low/medium/high/xhigh/max) is dropped the same way
  --group [--here] '\''<raw>'\''  start runs joined by a lone + or ; in one new tmux window, tiled (no question)
  --relaunch '\''<raw>'\''     the /run-agent skill: answers jobs/cancel/dry/errors itself, runs every run not marked `confirm`, and
                         hands every confirmation to a haiku session (launch.py)
  --cli <words...>       bin/run-agent: the same, confirming with read -p (or a tmux popup)
  --next <agent> [prompt] print an agent'\''s closing next step in two lines: a sentence, then the /run-agent line
  --dry-run ...          print the command, directory and run time; run and schedule nothing
  --handoff ...          usage-limit handoff in one call: schedule after the window (--need-tmux path), append a
                         "## Stopped at usage limit — <time> ET" section (stdin text, Uncommitted, Relaunch) to
                         plans/WORKER_NOTES.md, commit project files as "WIP: stopped at usage limit — ...",
                         print "Note: / Commit: / Relaunch:" lines; exit 0 whether or not scheduling worked
  --jobs, --cancel [id]  list pending scheduled runs / cancel one (the only one when no id is given)
  --revive               restart the runner of each pending run whose runner is gone (reboot, WSL restart);
                         skip (and log) the ones already overdue. Prints nothing
  --cwd <dir>, -C <dir>  start the new session in <dir> (must exist; <folder> = its basename);
                         outside tmux the printed command starts with cd '\''<dir>'\'' &&
  --clean                delete done/*.json and logs/* older than 30 days under ~/.claude/run-agent
  --resolve <dir>        print "<absolute dir><TAB>exists|missing" by the --cwd rules (exit 2 on a
                         bare name found nowhere, or a path that is a file); creates nothing'
# the built-in agents that `claude --agent` accepts (checked 2026-10-14; Bash and claude-code-guide are refused)
BUILTINS=(claude general-purpose Explore Plan statusline-setup)
BY_HAND="run /run-agent worker after window to schedule it by hand"

usage_error() {
  echo "$USAGE" >&2
  exit 2
}

# find_caller: sets caller, the agent whose session makes this call, "" for a person (a typed /run-agent is the
# person's even in an agent's session: the hook sets RUN_AGENT_HUMAN)
find_caller() {
  [ -z "${caller+known}" ] || return 0
  caller="${RUN_AGENT_FROM:-}"
  if [ -n "${RUN_AGENT_HUMAN:-}" ]; then
    caller=""
  elif [ -z "$caller" ]; then
    caller=$(python3 "$HERE/caller.py")
  fi
}

# parse_args <agent> [<prompt>] [<option>...] [-- <claude flag>...]: sets a variable for each
parse_args() {
  agent="$1" prompt="" dir="" target="" run_at="" at_text="" at_shown="" window=0 until_at="" need_tmux=0 ignored=""
  have_prompt=0
  local option value have_dir=0
  shift
  while [ $# -gt 0 ]; do
    option="$1"
    shift
    case "$option" in
      --cwd=*) value="${option#--cwd=}" ;;
      --at | --at-text | --at-shown | --until | --ignored | --target | --cwd | -C)
        [ $# -gt 0 ] || usage_error
        value="$1"
        shift
        ;;
    esac
    case "$option" in
      --) break ;;
      --window) window=1 ;;
      --need-tmux) need_tmux=1 ;;
      --dry-run) dry=1 ;;
      --at) run_at="$value" ;;
      --at-text) at_text="$value" ;;
      --at-shown) at_shown="$value" ;;
      --until) until_at="$value" ;;
      --ignored) ignored="$value" ;;
      --target)
        case "$value" in
          split | window | into:%* | "") target="$value" ;;
          *) usage_error ;;
        esac
        ;;
      --cwd | -C | --cwd=*)
        [ "$have_dir" = 0 ] || usage_error
        dir="$value" have_dir=1
        ;;
      *)
        [ "$have_prompt" = 0 ] || usage_error
        prompt="$option" have_prompt=1
        ;;
    esac
  done
  flags=("$@")
  [ "$have_dir" = 0 ] || find_named_dir
}

# find_named_dir: makes dir absolute; it must exist
find_named_dir() {
  resolve "$dir"
  dir="$RESOLVED"
  if [ "$RES_STATE" = missing ]; then
    echo "no such directory: $dir" >&2
    exit 2
  fi
}

# find_start: sets start, the folder the run starts in, and moved, what the printed line says when that is not this one
find_start() {
  start="$dir" moved=""
  if [ -z "$dir" ]; then
    start_of "$PWD"
    start="$START"
    moved="${MOVED:+ $MOVED}"
  fi
  folder="${start%/}"
  folder="${folder##*/}"
  folder="${folder:-/}"
}

# check_flags: a --model or --effort value claude would refuse is taken out of flags and named in dropped. What the
# typed words had wrong parse.py dropped already, and passes as --ignored.
check_flags() {
  local word checked=()
  if [ ${#flags[@]} -gt 0 ]; then
    while IFS= read -r -d '' word; do checked+=("$word"); done \
      < <(exec python3 "$HERE/parse.py" --check-flags "$agent" "$start" "${flags[@]}")
    if [ ${#checked[@]} -gt 0 ]; then # nothing came back: the check itself failed, and the flags stay as they are
      [ -z "${checked[0]}" ] || ignored="${ignored:+$ignored, }${checked[0]}"
      flags=()
      [ ${#checked[@]} -eq 1 ] || flags=("${checked[@]:1}")
    fi
  fi
  dropped="${ignored:+ ignored: $ignored}"
}

# quoted <text>: in single quotes for a shell
quoted() { printf "'%s'" "${1//\'/\'\\\'\'}"; }

# build_command: sets cmd (the claude command), shown and model_default (the model the run gets when no flag names one)
build_command() {
  local flag previous="" model="" has_name=0
  for flag in ${flags[@]+"${flags[@]}"}; do
    case "$previous" in --model | -m) model="$flag" ;; esac
    case "$flag" in
      --name | -n | --name=* | -n=*) has_name=1 ;;
      --model=* | -m=*) model="${flag#*=}" ;;
    esac
    previous="$flag"
  done
  model_default=""
  [ -n "$model" ] || model_default=$(exec python3 "$HERE/agent_defaults.py" model "$agent" "$start")
  [ "$has_name" = 1 ] || flags+=(--name "$agent: $folder (${model:-$model_default})")

  cmd=(claude --agent "$agent" ${prompt:+"$prompt"} "${flags[@]}")
  show_command "\"$prompt\""
}

# show_command <the prompt in quotes>: sets shown, the command as one line to read
show_command() {
  local flag previous=""
  shown="claude --agent $agent${prompt:+ $1}"
  for flag in "${flags[@]}"; do
    case "$previous" in
      --name | -n) shown+=" \"$flag\"" ;;
      *)
        case "$flag" in
          *[!A-Za-z0-9_@%+=:,./-]*) shown+=" $(quoted "$flag")" ;;
          *) shown+=" $flag" ;;
        esac
        ;;
    esac
    previous="$flag"
  done
  [ -z "$dir" ] || shown="cd $(quoted "$dir") && $shown"
}

# in_from_now <epoch>: in 3h 12m
in_from_now() {
  local minutes=$((($1 - ${RUN_AGENT_NOW:-$(exec date +%s)} + 30) / 60))
  [ "$minutes" -ge 0 ] || minutes=0
  if [ "$minutes" -ge 60 ]; then
    echo "in $((minutes / 60))h $((minutes % 60))m"
  else
    echo "in ${minutes}m"
  fi
}

print_dry_run() {
  echo "command: $shown${model_default:+ ($model_default, default)}$dropped"
  echo "dir: $start${moved:+ (you were in $PWD)}"
  if [ -n "$run_at" ]; then
    echo "run at: ${at_shown:-$(fmt "$run_at") (${at_text:-at $(fmt "$run_at")}, $(in_from_now "$run_at"))}"
    [ -z "$until_at" ] || echo "until: $(fmt "$until_at")"
  else
    echo "run at: now"
  fi
  echo "usage reset: $(python3 "$HERE/parse.py" --reset-shown || echo "not checked")"
  echo "dry run: nothing scheduled, nothing replaced"
}

print_command() {
  echo "not inside tmux; run:"
  case "$prompt" in
    *[\"\$\`\\]*) show_command "$(quoted "$prompt")" ;; # inside double quotes a shell reads these
  esac
  [ -z "$moved" ] || shown="cd $(quoted "$start") && $shown"
  [ "$agent" != worker ] || shown="${shown/claude --agent worker/$WORKER_ENV claude --agent worker}"
  echo "$shown"
  [ -z "$ignored" ] || echo "ignored: $ignored"
  [ -z "$moved" ] || echo "${moved# }"
}

start_now() {
  local wrap new where
  if [ -z "${TMUX:-}" ] || [ -z "${TMUX_PANE:-}" ]; then
    print_command
    exit 1
  fi
  wrap_claude "running: $shown$dropped$moved" "$agent" "${cmd[@]}"
  if [ -n "$target" ]; then
    if ! new=$(open_target "$target" "$TMUX_PANE" "$start" "$agent: $folder" "${wrap[@]}"); then
      echo "tmux could not open a $target" >&2
      exit 2
    fi
    where=$(tmux display -p -t "$new" '#{session_name}:#{window_index}.#{pane_index}' || echo "$new")
    echo "opened $where ($new): $shown$dropped$moved"
    return
  fi
  trust_dir "$start"
  tm_guard respawn-pane "${TMUX%%,*}"
  echo "running: $shown$dropped$moved"
  tmux respawn-pane -k -t "$TMUX_PANE" -c "$start" "${wrap[@]}"
}

# launch <mode> <words...>: launch.py, after telling what failed since a person last looked
launch() {
  local mark=()
  fire_waiting
  find_caller
  [ -n "$caller" ] || mark=(--mark)
  job failures ${mark[@]+"${mark[@]}"} || true
  exec python3 "$HERE/launch.py" "$@"
}

# run <arguments as in --help>: now, at a time, or as a dry run or a handoff
run() {
  case "${1:-}" in
    "" | --*) usage_error ;;
  esac
  parse_args "$@"
  find_caller
  if [ -z "$caller" ]; then
    [ "$dry" = 1 ] || fire_waiting
  elif [ -n "$target" ]; then
    echo "ignored: agents replace their own pane"
    target=""
  fi
  find_start
  check_agent "$agent" "$start"
  case "$agent" in
    worker | evaluator | helper) [ "$have_prompt" = 1 ] && [ "$handoff" = 0 ] || prompt="${prompt:-.}" ;;
  esac
  if [ "$handoff" = 1 ]; then
    exec python3 "$HERE/handoff.py" "$start" "$BY_HAND" "$agent" ${prompt:+"$prompt"} ${dir:+--cwd "$dir"} \
      -- ${flags[@]+"${flags[@]}"}
  fi
  check_flags
  build_command
  if [ "$dry" = 1 ]; then
    print_dry_run
  elif [ -n "$run_at" ]; then
    schedule
  else
    start_now
  fi
}

main() {
  local mode="${1:-}" reset
  dry=0 handoff=0
  [ $# -eq 0 ] || shift
  case "$mode" in
    --jobs | --clean | --failures | --health | --cancel) store_guard ;;
  esac
  # not in --help: --step and --hook are launch.py's, for the confirm session and the hook; --open, --failures, --health
  # and --reset-shown are for this folder's scripts and install.sh
  case "$mode" in
    --help | -h) echo "$USAGE" ;;
    --list) list_agents "$@" ;;
    --resolve)
      [ $# -eq 1 ] || usage_error
      resolve "$1"
      printf '%s\t%s\n' "$RESOLVED" "$RES_STATE"
      ;;
    --parse) exec python3 "$HERE/parse.py" "$@" ;;
    --relaunch | --cli | --group) launch "${mode#--}" "$@" ;;
    --step | --next | --hook) exec python3 "$HERE/launch.py" "${mode#--}" "$@" ;;
    --reset-shown) if reset=$(python3 "$HERE/parse.py" --reset); then echo "$(fmt "$reset")"; fi ;;
    --open) open_target "$@" ;;
    --jobs)
      fire_waiting
      exec python3 "$HERE/jobs.py" list
      ;;
    --clean) job clean ;;
    --failures) job failures "$@" ;;
    --health) job health ;;
    --cancel) job cancel "$@" ;;
    --revive) revive ;;
    --dry-run)
      dry=1
      run "$@"
      ;;
    --handoff)
      handoff=1
      run "$@"
      ;;
    *) run "$mode" "$@" ;;
  esac
}

main "$@"
