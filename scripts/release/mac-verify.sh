#!/usr/bin/env bash
# usage: scripts/release/mac-verify.sh            every check, about 4 minutes
#        scripts/release/mac-verify.sh --window   opens the evaluator's own Firefox window for 20 s, to look at
# Run it in Terminal on a Mac after ./install.sh. One PASS or FAIL line per feature of claude-config, with what was seen under
# a FAIL; the same goes to /Users/Shared/cc-verify/result.txt (CC_VERIFY_OUT=<file> puts it elsewhere). Exits 0 when no
# line is a FAIL. A check that needs Claude's login prints NOT CHECKED in an account that is not logged in. It reads this
# account's install and works in a scratch folder, with a job store, a tmux server and a usage-guard state of its own. One real Claude session (haiku, one short question) is started, to see that a scheduled
# run starts; that needs the login.
set -u

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
CLAUDE_HOME="$HOME/.claude"
OUT="${CC_VERIFY_OUT:-/Users/Shared/cc-verify/result.txt}"
AHEAD=120 # seconds until the scheduled run starts
# a shell opened before the install has neither folder on its PATH
export PATH="$HOME/.local/bin:$PATH:/opt/homebrew/bin:/usr/local/bin"

W="$(mktemp -d /tmp/cc-verify.XXXXXX)" || exit 2 # short: a tmux socket's path has a length limit
W="$(cd "$W" && pwd -P)"
export TMPDIR="$W/tmp"
mkdir -p "$TMPDIR" "$W/project"
passed=0
failed=0
unchecked=0

# shellcheck disable=SC2329  # the trap calls it
clean_up() {
  RUN_AGENT_HOME="$JOBS" "$RUN_AGENT" --cancel 1 > /dev/null 2>&1 # stopped early: the run is not due yet
  tmux -S "$W/tmux" kill-server 2> /dev/null
  # stopped with the window open: end its Firefox before its profile goes. One left running held 974 dead child
  # processes and used up the account's process limit (2026-12-23).
  [ ! -d "$W/window" ] || EVSHOW_STATE="$W/window" "$CLAUDE_HOME/local-tools/win.sh" close-cloaked > /dev/null 2>&1
  rm -rf "${W:?}"
  sleep 1 # the ended runner may still write its last line, into a folder it makes again
  rm -rf "${W:?}"
}
trap clean_up EXIT
# bash 3.2 skips the EXIT trap when a signal ends it
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

say() { printf '%s\n' "$*" | tee -a "$OUT"; }

# check <what is true when it passes> <function>: the function's output is shown when it fails
check() {
  local seen
  if seen="$("$2" 2>&1)"; then
    passed=$((passed + 1))
    say "PASS $1"
  else
    failed=$((failed + 1))
    say "FAIL $1"
    say "$(printf '%s\n' "$seen" | tail -15 | sed 's/^/       /')"
  fi
}

# check_logged_in: a check for an account that is logged in to Claude; without a login nothing was seen, so it is no PASS
check_logged_in() {
  if [ "$logged_in" = 1 ]; then
    check "$@"
  else
    unchecked=$((unchecked + 1))
    say "NOT CHECKED $1 (this account is not logged in to Claude)"
  fi
}

# has <text> <words>...: the text holds each of them
has() {
  local text="$1" words
  shift
  for words in "$@"; do
    case "$text" in
      *"$words"*) ;;
      *)
        printf 'expected "%s" in:\n%s\n' "$words" "$text"
        return 1
        ;;
    esac
  done
}

# ---- the install -------------------------------------------------------------------------------------------------------

installed() {
  local seen
  seen="$("$REPO/install.sh" --check 2>&1)"
  has "$seen" "all checks passed" || {
    printf '%s\n' "$seen" | grep -E '^ *(FAIL|WARN)'
    return 1
  }
}

new_shell() { /bin/zsh -lic 'command -v claude tmux tmux-quad guard run-agent uv > /dev/null || { echo "not all on PATH: $PATH"; exit 1; }'; }

version() { "$REPO/scripts/release/check-version.sh"; }

updated() {
  git -C "$REPO" rev-parse -q --verify refs/tags/v1.3.1 > /dev/null || git -C "$REPO" fetch -q --tags origin
  "$REPO/scripts/release/update-from.sh" v1.3.1
}

# an older release's settings.json with a choice of the user's: the choice stays, the hook gets its wider matcher once
settings_merged() {
  python3 - "$REPO/settings.json" "$W/user.json" << 'PY' || return 1
import json, sys
hooks = json.load(open(sys.argv[1], encoding="utf-8"))["hooks"]["PostToolUse"]
# only the usage guard's entry had a narrower matcher in older releases; any other entry (the format hook) stays as it is
old = [dict(entry, matcher="Bash|Monitor") if "usage_guard.py" in json.dumps(entry) else entry for entry in hooks]
json.dump({"effortLevel": "low", "hooks": {"PostToolUse": old}}, open(sys.argv[2], "w", encoding="utf-8"))
PY
  python3 "$REPO/scripts/merge-settings.py" "$REPO/settings.json" "$W/user.json" "$W/merged.json" || return 1
  python3 - "$REPO/settings.json" "$W/merged.json" << 'PY'
import json, sys
repo, merged = (json.load(open(path, encoding="utf-8")) for path in sys.argv[1:])
print("effortLevel", merged.get("effortLevel"), "PostToolUse", json.dumps(merged["hooks"]["PostToolUse"])[:600])
same = merged["hooks"]["PostToolUse"] == repo["hooks"]["PostToolUse"]
sys.exit(not (same and merged["effortLevel"] == "low" and merged["cleanupPeriodDays"] == repo["cleanupPeriodDays"]))
PY
}

# ---- the usage guard ---------------------------------------------------------------------------------------------------

# the hook commands of the installed settings.json, given what Claude Code sends; the guard's state goes to a scratch home
guard_hooks() {
  mkdir -p "$W/account" && ln -sfn "$CLAUDE_HOME" "$W/account/.claude"
  git init -q "$W/project" 2> /dev/null
  HOME="$W/account" python3 - "$W/project" << 'PY'
import json, os, re, subprocess, sys

project, home = sys.argv[1], os.environ["HOME"]
settings = json.load(open(home + "/.claude/settings.json", encoding="utf-8"))


def hook(tool, **tool_input):
    call = {"hook_event_name": "PreToolUse", "session_id": "verify", "cwd": project, "tool_name": tool}
    call.update(tool_input=tool_input, tool_use_id="toolu_verify", agent_type="worker")
    said = ""
    for entry in settings["hooks"]["PreToolUse"]:
        if re.fullmatch(entry["matcher"], tool):
            for one in entry["hooks"]:
                run = subprocess.run(["/bin/sh", "-c", one["command"]], input=json.dumps(call), capture_output=True, text=True)
                said += f"[{run.returncode}] {run.stdout}{run.stderr}"
    return said


REFUSED = ("[2] blocked by usage-guard:", "guarded file", "guard allow edits 30")
guarded, plain = home + "/.claude/settings.json", project + "/notes.md"
wanted = [
    ("an Edit of settings.json is refused", hook("Edit", file_path=guarded, old_string="a", new_string="b"), REFUSED),
    ("a Write of settings.json is refused", hook("Write", file_path=guarded, content="x"), REFUSED),
    ("a shell write to settings.json is refused", hook("Bash", command="echo x >> " + guarded), REFUSED),
    ("a Write of a project file passes", hook("Write", file_path=plain, content="x"), None),
    ("git status passes", hook("Bash", command="git status"), None),
]
wrong = [
    f"{what}: got {got}"
    for what, got, want in wanted
    if (got.strip() != "[0]" if want is None else any(words not in got for words in want))
]
print("\n".join(wrong))
sys.exit(bool(wrong))
PY
}

# in the account's own home, also when HOME is a scratch one: the guard lets a test home past its "inside Claude" refusal
guard_cases() {
  local seen home
  home="$(python3 -c 'import os, pwd; print(pwd.getpwuid(os.getuid()).pw_dir)')"
  seen="$(env -i PATH=/usr/bin:/bin:/usr/sbin:/sbin HOME="$home" TMPDIR="$TMPDIR" LANG=C.UTF-8 \
    /bin/bash "$REPO/test/fixtures/usage-guard/suite.sh" --cases 2>&1)"
  has "$seen" " passed, 0 failed"
}

# the scheduled run's own project, so there is a session to count in an account that has no other
guard_totals() (
  cd "$W/scheduled" || return 1
  has "$(guard usage today 2>&1)" "scheduled: " "main session" "Haiku"
)

# ---- skills ------------------------------------------------------------------------------------------------------------

scratch_repo() { # scratch_repo <folder>; the shell moves into it
  mkdir -p "$1/plans" && cd "$1" || return 1
  git init -q -b main && echo 'plans/' > .gitignore
  git config user.name verify && git config user.email verify@example.invalid
}

code_cleanup() (
  [ -r "$CLAUDE_HOME/skills/code-cleanup/SKILL.md" ] || {
    echo "the skill is not in $CLAUDE_HOME/skills"
    return 1
  }
  scratch_repo "$W/cleanup" || return 1
  printf 'def add(a, b):\n    return a + b\n' > sums.py
  git add . && git commit -qm start
  has "$(python3 "$CLAUDE_HOME/skills/code-cleanup/scripts/survey.py" survey 2>&1)" Python sums.py
)

# judge mode with the tests' stand-in for the judges: two faults, then a candidate with none
judged_loop() (
  local loop="$CLAUDE_HOME/skills/judge-loop/scripts/judge-loop.py" k seen
  scratch_repo "$W/loop" || return 1
  mkdir -p "$W/judges" "$W/judges-log" plans/loop/anchors
  cp "$REPO/test/fixtures/judge-loop/claude" "$W/judges/claude" && chmod +x "$W/judges/claude"
  export PATH="$W/judges:$PATH" FAKE_CTL="$W/judges-log"
  # shellcheck disable=SC2016  # the loop expands them
  printf '# Spec: scratch\n\n## Judged loop\nMode: judge\nWanted: a calm text\nCapture: `cp text.txt "$LOOP_OUT/text.txt"`\nGuard: `true`\nTime limit: 1h\n' > plans/PLAN.md
  echo 'MAJORS=3' > plans/loop/anchors/wrong-damaged.txt
  echo 'MAJORS=4' > plans/loop/anchors/wrong-subject.txt
  echo 'MAJORS=2' > text.txt
  git add . && git commit -qm start
  "$loop" check || return 1
  "$loop" baseline || return 1
  k=0
  for faults in 1 0 2; do
    k=$((k + 1))
    echo "MAJORS=$faults" > text.txt
    "$loop" cand "$k" "fault $k" "change $k" || return 1
  done
  seen="$("$loop" round 2>&1)"
  has "$seen" "kept candidate 2" PASS
)

restore_sessions() {
  has "$("$CLAUDE_HOME/skills/restore-sessions/scripts/stop-time.sh" 2>&1)" "$(printf 'stop\t')" "$(printf 'boot\t')"
}

# ---- run-agent ---------------------------------------------------------------------------------------------------------

RUN_AGENT="$CLAUDE_HOME/skills/run-agent/scripts/run-agent.sh"
JOBS="$W/run-agent"

# schedule_run: in a pane of a tmux server of its own, as a person would; the runner starts the session in that pane
schedule_run() {
  local at=$(($(date +%s) + AHEAD)) name
  scratch_repo "$W/scheduled" || return
  for name in $(compgen -e); do
    case "$name" in CLAUDE* | TMUX* | RUN_AGENT*) unset "$name" ;; esac
  done
  export RUN_AGENT_HOME="$JOBS" RUN_AGENT_HUMAN=1
  tmux -S "$W/tmux" new-session -d -x 120 -y 40 -c "$W/scheduled" \
    "'$RUN_AGENT' claude 'What is 17 times 3? Reply with the number only.' --at $at --at-text 'in 2 min' -- --model haiku > '$W/scheduled.out' 2>&1; exec /bin/sh"
}

# within <seconds> <command>...: tries it every 2 s
within() {
  local end=$(($(date +%s) + $1))
  shift
  until "$@" > /dev/null 2>&1; do
    [ "$(date +%s)" -lt "$end" ] || return 1
    sleep 2
  done
}

pane() { tmux -S "$W/tmux" capture-pane -p; } # the one pane there is: its window number is the user's tmux.conf's

run_listed() {
  within 20 grep -q . "$W/scheduled.out"
  local seen
  seen="$(RUN_AGENT_HOME="$JOBS" "$RUN_AGENT" --jobs 2>&1)"
  has "$seen" "#1" "claude" "haiku" || {
    cat "$W/scheduled.out"
    return 1
  }
}

run_started() {
  within $((AHEAD + 60)) grep -q '  fired' "$JOBS/jobs.log" || {
    cat "$JOBS/jobs.log" "$W/scheduled.out"
    pane
    return 1
  }
}

run_answered() {
  within 90 answer_shown || {
    pane
    return 1
  }
}
answer_shown() { pane | grep -qE '(^|[^0-9])51([^0-9]|$)'; }

run_flags() {
  local seen
  seen="$("$RUN_AGENT" --dry-run worker "." -- --model opus --effort high 2>&1)"
  has "$seen" "--agent worker" "--model opus" "--effort high"
}

run_next() {
  local seen
  seen="$("$RUN_AGENT" --next evaluator "." 2>&1)"
  has "$seen" "/run-agent evaluator"
}

# server <file> <tool>...: the MCP server starts through uv and names these tools. The first start downloads its Python.
server() {
  local file="$1" seen=""
  shift
  for _ in 1 2 3; do
    seen="$(python3 "$REPO/test/fixtures/mcp-list-tools.py" "$file" 2>&1)" && has "$seen" "$@" && return
  done
  echo "$seen"
  return 1
}
run_server() { server "$CLAUDE_HOME/skills/run-agent/mcp/server.py" run jobs cancel next handoff; }
assistant_server() { server "$REPO/assistant/mcp/server.py" assistant_launch assistant_schedule; }

# ---- what is drawn -----------------------------------------------------------------------------------------------------

phone_pictures() {
  local shot="$CLAUDE_HOME/local-tools/phone-shot.sh" top seen
  top='<!doctype html><meta name="viewport" content="width=device-width"><style>html,body{margin:0}div{background:linear-gradient(#fff,#36c)}</style>'
  echo "$top<div style=\"height:2300px\">long</div>" > "$W/long.html"
  echo "$top<div style=\"height:300px\">short</div>" > "$W/short.html"
  seen="$("$shot" "$W/long" html "$W/long.html" 2>&1)"
  has "$seen" "long-p1.png 780x1688" "long-p2.png 780x1688" "long-p3.png 780x1224" || return 1
  seen="$("$shot" "$W/short" html "$W/short.html" 2>&1)"
  has "$seen" " 780x600"
}

status_line() {
  local line
  line="$(printf '{"workspace":{"current_dir":"%s","project_dir":"%s"},"model":{"display_name":"Opus 5.6"},"effort":{"level":"high"},"rate_limits":{"five_hour":{"used_percentage":15},"seven_day":{"used_percentage":75}}}' \
    "$W/project" "$W/project" | bash "$CLAUDE_HOME/statusline.sh" 2>&1)"
  has "$line" project "Opus" "15%" "75%"
}

# user_firefoxes: the pids of the Firefoxes a person opened; a tool's own (a profile folder named, or headless) comes and goes
user_firefoxes() {
  local pid
  for pid in $(pgrep -x firefox | sort); do
    ps -o command= -p "$pid" | grep -qE -- ' --?(profile|headless)( |$)' || printf '%s ' "$pid"
  done
}

# the evaluator's own window: a Firefox beside the user's, ended by its close
own_window() {
  local win="$CLAUDE_HOME/local-tools/win.sh" title="cc-verify window" seen id own pid before
  before="$(user_firefoxes)"
  export EVSHOW_STATE="$W/window"
  mkdir -p "$EVSHOW_STATE"
  echo "<!doctype html><title>$title</title><h1>The evaluator's own Firefox window</h1><p>It closes by itself. Your own Firefox stays as it was." > "$W/window.html"
  "$CLAUDE_HOME/local-tools/win-app.sh" --hidden --title "$title" firefox -new-window "file://$W/window.html"
  seen="$("$win" show "$title" 2>&1)"
  has "$seen" "shown: " "mode=firefox" || return 1
  sleep "${1:-1}"
  id="$(printf '%s\n' "$seen" | awk '/^shown: / { print $2 }')"
  own="$(cat "$EVSHOW_STATE/item/$id.pid")"
  "$win" close "$id"
  if [ -z "$own" ] || kill -0 "$own" 2> /dev/null; then
    echo "the evaluator's Firefox (pid ${own:-not recorded}) did not close"
    return 1
  fi
  for pid in $before; do
    kill -0 "$pid" 2> /dev/null || {
      echo "a Firefox that was open before (pid $pid) is gone"
      return 1
    }
  done
}

# ------------------------------------------------------------------------------------------------------------------------

[ "$(uname -s)" = Darwin ] || {
  echo "mac-verify.sh: this is not a Mac" >&2
  exit 2
}
if [ "${1:-}" = --window ]; then
  own_window 20
  exit
fi

logged_in=0
[ "$(claude auth status 2> /dev/null | python3 -c 'import json, sys; print(json.load(sys.stdin)["loggedIn"])' 2> /dev/null)" != True ] || logged_in=1
mkdir -p "$(dirname "$OUT")" && : > "$OUT" || exit 2
say "claude-config $(sed -n 's/^version *= *"\(.*\)"/\1/p' "$REPO/pyproject.toml") at $(git -C "$REPO" rev-parse --short HEAD), account $(id -un), macOS $(sw_vers -productVersion), $(TZ=EST5EDT date '+%Y-%m-%d %I:%M %p') ET"
(schedule_run) > "$W/schedule.err" 2>&1
check "install: ./install.sh --check passes" installed
check "install: a new shell finds claude, tmux, tmux-quad, guard, run-agent and uv" new_shell
check "run-agent --jobs: a run set 2 minutes ahead is listed" run_listed
check "run-agent --model and --effort reach the claude command" run_flags
check "run-agent --next prints the next step" run_next
check "run-agent: its server starts through uv and has run, jobs, cancel, next and handoff" run_server
check "assistant: its server starts through uv" assistant_server
check "check-version.sh: the version is the same in every file" version
check "settings merge: the user's choice stays and the older hook gets the new matcher once" settings_merged
check "update-from.sh v1.3.1: the update by UPDATING.md passes --check" updated
check "usage guard: the installed hooks refuse an edit of settings.json, name the line that allows it, and leave other calls alone" guard_hooks
check "usage guard: its own cases pass (refusals, allow, Edit and Write, launch counts, a Claude session refused)" guard_cases
check "/code-cleanup: the survey reads a project" code_cleanup
check "judged loop: with stand-in judges the best of three candidates is kept and passes" judged_loop
check "/restore-sessions: the time of the last stop is found" restore_sessions
check "phone pictures: a long page is cut at its end, a short one at its content" phone_pictures
check "status line: project, model and both usage windows are drawn" status_line
check "evaluator's window: a Firefox of its own opens and closes, the others stay" own_window
check "run-agent: the scheduled run started at its time" run_started
check_logged_in "run-agent: the started session answered its question" run_answered
check_logged_in "guard usage: the tokens of that session are counted" guard_totals
say "$passed passed, $failed failed$([ "$unchecked" = 0 ] || echo ", $unchecked not checked")"
echo "written to $OUT"
[ "$failed" -eq 0 ]
