#!/usr/bin/env bats
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# Where a typed /run-agent command would run: --cwd, -C, bare folder names, and what is printed outside tmux.
load ../helpers/common
load ../helpers/run-agent

setup() {
  ra_setup
  load ../fixtures/run-agent/tilde
  # the line to type for a worker carries the subagent caps (usage-guard R15)
  WE="CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1"
  LAST_USAGE="                         bare name found nowhere, or a path that is a file); creates nothing"
}
teardown() { ra_teardown; }

# bats file_tags=feature:run-agent

# c <exit code> <the line printed last> <arguments>: one case of ra_check, named by its arguments
c() { echo "case: ${*:3}"; ra_check "$@"; }

@test "/run-agent with a folder prints the cd line: absolute, relative with -C, --cwd= with a space, tilde" {
  c 1 "cd '$T/sibling' && claude --agent planner \"x\" --name \"planner: sibling (fable)\"" planner x --cwd "$T/sibling"
  # a worker line carries the subagent caps
  c 1 "cd '$T/sibling' && $WE claude --agent worker \".\" --name \"worker: sibling (sonnet)\"" worker -C ../sibling
  c 1 "cd '$T/my project' && $WE claude --agent worker \"go\" --model opus --name \"worker: my project (opus)\"" \
    worker go "--cwd=$T/my project" -- --model opus
  c 1 "cd '$TEST_HOME' && $WE claude --agent worker \".\" --name \"worker: $(basename "$TEST_HOME") (sonnet)\"" worker --cwd "$TILDE_ALONE"
}

@test "/run-agent a bare folder name means the sibling of the start folder, unless the current folder has one" {
  c 1 "cd '$T/sibling' && $WE claude --agent worker \".\" --name \"worker: sibling (sonnet)\"" worker --cwd sibling
  cd "$T/repo/sub"
  c 1 "cd '$T/sibling' && $WE claude --agent worker \".\" --name \"worker: sibling (sonnet)\"" worker --cwd sibling
  mkdir -p "$T/repo/sub/sibling"
  c 1 "cd '$T/repo/sub/sibling' && $WE claude --agent worker \".\" --name \"worker: sibling (sonnet)\"" worker --cwd sibling
}

@test "/run-agent a folder that is missing, found nowhere or a file is refused and nothing is created" {
  touch "$T/afile"
  c 2 "no such directory: nope-xyz (looked in $T/repo, $T)" worker --cwd nope-xyz
  c 2 "no such directory: $T/missing" worker --cwd "$T/missing"
  assert_file_not_exist "$T/missing"
  c 2 "no such directory: $TEST_HOME/no-such-run-agent-dir-$$" worker --cwd "$TILDE_DIR_MISSING"
  assert_file_not_exist "$TEST_HOME/no-such-run-agent-dir-$$"
  c 2 "not a directory: $T/afile" worker --cwd "$T/afile"
}

@test "/run-agent without a folder names the run after the git root; a planner without a prompt passes none" {
  c 1 "$WE claude --agent worker \".\" --name \"worker: repo (sonnet)\"" worker
  # from a subfolder it starts at the git root, and says so on the last line
  cd "$T/repo/sub"
  c 1 "started in $T/repo (you were in $T/repo/sub)" worker
  has "$output" "^cd '$T/repo' && $WE claude --agent worker \".\" --name \"worker: repo (sonnet)\"\$"
  cd "$T/repo"
  c 1 "claude --agent planner \"x\" --model opus --name \"planner: repo (opus)\"" planner x -- --model opus
  c 1 "claude --agent planner --name \"planner: repo (fable)\"" planner
  c 1 "cd '$T/sibling' && claude --agent planner --name \"planner: sibling (fable)\"" planner --cwd "$T/sibling"
}

@test "/run-agent an extra word or two folders show the usage text" {
  c 2 "$LAST_USAGE" worker . extra
  c 2 "$LAST_USAGE" worker --cwd a -C b
}

@test "/run-agent a typed --name wins over the folder name" {
  ra_check 1 "cd '$T/sibling' && $WE claude --agent worker \"x\" --name \"mine\"" worker x --cwd "$T/sibling" -- --name mine
}

@test "run-agent --resolve collapses . and .. in a folder path and says whether it exists" {
  echo "case: $T/repo/./sub/../sub/"
  run ra --resolve "$T/repo/./sub/../sub/"
  assert_output "$T/repo/sub	exists"
  echo "case: $TILDE_DIR_MISSING"
  run ra --resolve "$TILDE_DIR_MISSING"
  assert_output "$TEST_HOME/no-such-run-agent-dir-$$	missing"
}
