# Shared by test/quick/autopilot.bats and test/machine/autopilot*.bats: a scratch project, a stand-in claude and
# phone-shot (test/fixtures/autopilot/), and the steps an orchestrator runs.
A="$REPO/skills/autopilot/scripts/autopilot.sh"
RUN_AGENTS="orchestrator builder checker judge"

ap_setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "autopilot starts detached jobs and needs git worktrees and a Unix process table" ;;
  esac
  temp_home
  T="$(cd "$BATS_TEST_TMPDIR" && pwd -P)"
  P="$T/proj"
  mkdir -p "$P" "$T/ctl"
  export AUTOPILOT_HOME="$T/ah" FAKE_CTL="$T/ctl" AUTOPILOT_POLL=0.1
  export AUTOPILOT_CLAUDE="$REPO/test/fixtures/autopilot/claude"
  export AUTOPILOT_PHONE_SHOT="$REPO/test/fixtures/autopilot/phone-shot.sh"
  export AUTOPILOT_RUN_AGENT="$REPO/test/fixtures/autopilot/run-agent.sh"
  export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
  unset PHASES AUTOPILOT_PHASE AUTOPILOT_RUN_DIR AUTOPILOT_JOB AUTOPILOT_ROUND AUTOPILOT_STALL_MIN AUTOPILOT_RESET_IN AUTOPILOT_CLAUDE_FLAGS
  git -C "$P" init -q -b main
  echo hi > "$P/README"
  git -C "$P" add README
  git -C "$P" commit -qm init
  cd "$P" || return 1
}

ap_teardown() {
  [ -n "${T:-}" ] || return 0
  local f pid
  cd / || return 1
  for f in "$T"/proj/plans/auto/*/jobs/*.pid; do
    [ -f "$f" ] || continue
    pid="$(cat "$f")"
    kill -9 -- "-$pid" 2>/dev/null || kill -9 "$pid" 2>/dev/null || true
  done
  ps -A -o pid=,command= 2>/dev/null | grep -F "$T/" | grep -v grep | while read -r pid f; do
    [ "$pid" != "$$" ] && kill -9 "$pid" 2>/dev/null
  done
  return 0
}

# ap <subcommand...>: one autopilot call; its jobs outlive it, so they get none of bats' file descriptors.
ap() {
  local rc=0
  without_bats_fds "$A" "$@" > "$T/out" 2>&1 || rc=$?
  cat "$T/out"
  return "$rc"
}

# settled [start flags]: the directive (one phase), two criteria (a command, and a command with a screen capture), one
# gallery item and an approach line per builder, tried and started. PHASES=2 before it: c1 is phase 1, c2 phase 2.
settled() {
  local k two=1
  [ "${PHASES:-1}" = 2 ] && two=2
  ap init >/dev/null || return 1
  D="$P/plans/auto/$(ls "$P/plans/auto")"
  printf '# Directive\n\n## The user'"'"'s words\n\n- "Make answer.txt hold 42, and\n  say who made it"\n- Builders: "3"\n\n## What to build\n\nMake answer.txt hold 42.\n\n## Phase 1\n\nThe answer file (alpha-part).\n' > "$D/DIRECTIVE.md"
  [ "$two" = 1 ] || printf '\n## Phase 2\n\nThe who file (beta-part).\n' >> "$D/DIRECTIVE.md"
  cat > "$D/criteria.json" <<J
{"criteria": [
 {"id": "c1", "phase": 1, "text": "answer.txt holds 42", "short": "The answer file holds 42", "check": "test \"\$(cat answer.txt)\" = 42 && test -e block && exit 1; test \"\$(cat answer.txt)\" = 42", "passes": false},
 {"id": "c2", "phase": $two, "text": "who.txt names the builder", "short": "The who file names its maker", "check": "grep -q built who.txt", "screen": "text who.txt", "passes": false}],
 "gallery": [{"title": "The answer", "input": "What is the answer?", "screen": "text answer.txt"}]}
J
  mkdir -p "$D/approaches"
  for k in 1 2 3 4 5; do echo "Approach of b$k: way number $k" > "$D/approaches/b$k.md"; done
  NEXT_CHECK="next: check 1; check 2; check 3"
  if [ "${2:-}" = 1 ]; then NEXT_CHECK="next: check 1"; fi
  if [ "${2:-}" = 2 ]; then NEXT_CHECK="next: check 1; check 2"; fi
  ap validate >/dev/null && ap try >/dev/null && ap start "$@" >/dev/null
}

status_has() { ap status | grep -qE -- "$1"; }
# until_status <pattern>: wait until the status line matches.
until_status() { wait_until 60 status_has "$1" || { echo "status never matched /$1/: $(ap status)"; return 1; }; }

# kept: built, one clean build kept after the last phase (a one-phase run); the status line then reads `next: gallery`.
kept() {
  built || return 1
  if status_has 'next: judge'; then ap judge >/dev/null; fi
  until_status 'next: phase' && ap phase >/dev/null && until_status 'next: gallery'
}

# finished: kept and the gallery captured; the status line then reads `next: report`. Nothing is merged.
finished() { kept && ap gallery >/dev/null && until_status 'next: report'; }

# again: the next round or phase, launched and checked.
again() {
  ap launch all >/dev/null && until_status "$NEXT_CHECK" || return 1
  ap check all >/dev/null && until_status 'next: (judge|phase|round)'
}

# label_lines <REPORT.md>: fails, printing them, when a bullet is not `Label: value`.
label_lines() {
  if grep -n '^- ' "$1" | grep -vE '^[0-9]+:- [A-Z][A-Za-z0-9 -]*: .+'; then return 1; fi
}

# built: worktrees made, every builder finished and checked.
built() {
  ap worktrees >/dev/null && ap launch all >/dev/null && until_status "$NEXT_CHECK" || return 1
  ap check all >/dev/null && until_status 'next: (judge|phase|round)'
}
