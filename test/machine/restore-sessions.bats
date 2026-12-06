#!/usr/bin/env bats
# Moved here from test/quick/restore-sessions.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: restore-sessions is for WSL and drives tmux, which Git Bash lacks
# The restore-sessions skill's scripts, offline: its own eval transcripts, made-up ones, and a fake tmux.

load ../helpers/common

setup() {
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) skip "restore-sessions is for WSL and drives tmux, which Git Bash lacks" ;; esac
  temp_home
  export TZ="EST5EDT,M3.2.0,M11.1.0"
  unset RS_PROJECTS RS_SESSIONS RS_TMUX_L RS_SEED
  SKILL="$REPO/skills/restore-sessions"
  S="$SKILL/scripts"
  FX="$REPO/test/fixtures/restore-sessions"
  P="$BATS_TEST_TMPDIR/projects"
  OUT="$BATS_TEST_TMPDIR/out"
  WORK="$TEST_HOME/work"
  T="$(printf '\176')"   # the tilde the scripts print for the home folder
  export FAKE_TMUX_DIR="$BATS_TEST_TMPDIR/tmux" FAKE_PROCS="$BATS_TEST_TMPDIR/procs" FAKE_BOOTS="$BATS_TEST_TMPDIR/boots"
  mkdir -p "$P" "$WORK" "$FAKE_TMUX_DIR/kids" "$FAKE_TMUX_DIR/cap" "$FAKE_TMUX_DIR/cap-shell"
  PATH="$FX/bin:$PATH"
  # GNU date and touch are what the scripts and eval setups are written for; fill in where they are missing.
  if ! command date -d @0 +%s >/dev/null 2>&1; then PATH="$FX/gnu:$PATH"; fi
  export PATH
  STOP="2026-10-15 04:56:11"
  A=aaaaaaaa-0000-4000-8000-000000000001
  B=bbbbbbbb-0000-4000-8000-000000000002
  C=cccccccc-0000-4000-8000-000000000003
  D=dddddddd-0000-4000-8000-000000000004
  E=eeeeeeee-0000-4000-8000-000000000005
  F=ffffffff-0000-4000-8000-000000000006
}

# session <id> <folder name> <hh:mm:ss on the 15th> [key=value ...]
session() {
  local id="$1" name="$2" at="$3"; shift 3
  mkdir -p "$WORK/$name"
  python3 "$FX/mksession.py" "$P" "$id" "$WORK/$name" "2026-10-15 $at" "$@"
}
find_sessions() { bash "$S/find-sessions.sh" "$@"; }
candidates() { find_sessions "$STOP" "$P" > "$BATS_TEST_TMPDIR/cand.tsv"; }
plan() { bash "$S/plan.sh" --candidates "$BATS_TEST_TMPDIR/cand.tsv" --out "$OUT" --projects "$P" "$@"; }
# pane <session> <window> <pane> <id> <command> <pid>
pane() { printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$@" >> "$FAKE_TMUX_DIR/panes"; }
eval_copy() {
  cp -R "$SKILL/evals/$1" "$BATS_TEST_TMPDIR/eval"
  bash "$BATS_TEST_TMPDIR/eval/setup.sh"
}

# a finished apply.sh run, as verify.sh reads it: one pet pane and one resumed pane showing agent $1
applied() {
  mkdir -p "$OUT"
  export RS_TMUX_L=fake LC_ALL=en_US.UTF-8
  pane 0 1 1 %1 terminal-pet 999999001
  pane 0 1 2 %2 claude 999999002
  {
    printf '0:1.1\tpet\tnew pane\tnew:1\t\t\t\t\t\t\tdog\t\n'
    printf '0:1.2\tclaude\tnew pane\tnew:2\t%s\t%s\tworker\tclaude-sonnet-5-5\tauto\tyes\t\t\n' "$A" "$WORK/alpha"
  } > "$OUT/plan.tsv"
  printf 'new:1\t%%1\t0:1.1\t0:1.1\nnew:2\t%%2\t0:1.2\t0:1.2\n' > "$OUT/panes-final.tsv"
  echo "pet" > "$FAKE_TMUX_DIR/cap/%1"
  printf '──────── %s ──\n❯ \n  auto mode on   Sonnet 5.5\n' "$1" > "$FAKE_TMUX_DIR/cap/%2"
  echo "\$ cd '$WORK/alpha' && claude --resume $A --model claude-sonnet-5-5" > "$FAKE_TMUX_DIR/cap-shell/%2"
}

# verify_says <pane> <what is wrong>: verify.sh reports that failure for that pane
verify_says() {
  run bash "$S/verify.sh" "$OUT" --no-wait --no-screenshot
  assert_a_line_matches "^- FAIL $1 .*$2"
}
screen() { printf '──────── worker ──\n%s\n  %s\n' "$1" "$2" > "$FAKE_TMUX_DIR/cap/%2"; }

# bats test_tags=feature:restore-sessions
@test "apply resumes each session with the model it was using" {
  mkdir -p "$OUT" "$WORK/alpha"
  pane 0 0 0 %0 bash 100
  echo '$ ' > "$FAKE_TMUX_DIR/cap/%0"
  printf 'resume\t0:0\t%%0\t%s\t%s\tclaude-sonnet-5-5\n' "$WORK/alpha" "$A" > "$OUT/ops.tsv"
  : > "$OUT/plan.tsv"
  RS_NO_WT=1 run bash "$S/apply.sh" "$OUT"
  assert_success
  run grep -F "claude --resume $A" "$FAKE_TMUX_DIR/calls.log"
  assert_output --partial "cd '$WORK/alpha' && claude --resume $A --model claude-sonnet-5-5"
}

# bats test_tags=feature:restore-sessions
@test "verify fails a pane with no Claude prompt, typed input, or a trust question" {
  applied worker
  printf 'still loading\n' > "$FAKE_TMUX_DIR/cap/%2"
  verify_says 0:1.2 "no Claude prompt"
  screen '❯ half a message' 'auto mode on   Sonnet 5.5'
  verify_says 0:1.2 "input box is not empty"
  screen '❯ ' 'auto mode on   Sonnet 5.5'
  printf 'Do you trust this folder?\n' >> "$FAKE_TMUX_DIR/cap/%2"
  verify_says 0:1.2 "Claude is asking whether to trust"
}

# bats test_tags=feature:restore-sessions
@test "verify fails a pane whose resume line is missing or was typed over, or whose session was not found" {
  applied worker
  echo '$ ls' > "$FAKE_TMUX_DIR/cap-shell/%2"
  verify_says 0:1.2 "resume line not found on the shell screen"
  applied_line="\$ cd '$WORK/alpha' && claude --resume $A --model claude-sonnet-5-5"
  printf '%s\n$ echo typed-later\n' "$applied_line" > "$FAKE_TMUX_DIR/cap-shell/%2"
  verify_says 0:1.2 "more input after the resume line"
  printf '%s\n' "$applied_line" > "$FAKE_TMUX_DIR/cap-shell/%2"
  screen 'No conversation found with session ID' 'auto mode on'
  verify_says 0:1.2 "claude says the session was not found"
}
