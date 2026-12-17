#!/usr/bin/env bats
# Scenario windows: CLAUDE_CONFIG_INSTALL_OS=windows with symlinks refused. It is what install.sh does when told it
# is on Windows without WSL; the real Git Bash run of the install tests is on the Windows CI runner.

load ../helpers/common
load ../helpers/install-bats

setup_file() { install_setup_file windows; }
teardown_file() { install_teardown_file; }

# bats test_tags=feature:windows-install
@test "windows: install.sh succeeds and copies what it cannot link" {
  passed "windows: install.sh exits 0"
  passed "windows: it says it copied"
  passed "windows: the planner agent is a real file"
  passed "windows: every installed agent and skill"
}

# bats test_tags=feature:windows-install,feature:install-check
@test "windows: --check accepts the copies" {
  passed "windows: --check exits 0"
  passed "windows: --check passes every agent and skill"
}

# bats test_tags=feature:windows-install
@test "windows: a rerun succeeds and the clone is unchanged" {
  passed "windows: a rerun replaces"
  passed "windows: the rerun keeps none"
  passed "windows: the clone is unchanged"
}

# bats test_tags=feature:windows-install,escape:windows-stale-copy
@test "windows: a rerun after an update refreshes unedited copies and keeps edited ones" {
  passed -n 2 "windows: a rerun after an update refreshes"
  passed "windows: a copy you edited is kept"
}

# bats test_tags=feature:windows-install
@test "windows: installing into a home already in use keeps your agent, CLAUDE.md and setting" {
  passed "windows: a home already in use installs"
  passed "windows: your own agent and CLAUDE.md"
  passed "windows: it says it kept your agent"
  passed "windows: your own setting stays"
  passed "windows: the agents you did not have"
}

# bats test_tags=feature:windows-install
@test "windows: projects and repo are saved in claude-config.json as drive-letter paths, which Windows programs can open" {
  passed "windows: projects and repo in claude-config.json start with a drive letter"
  passed "windows: --check knows the clone by its drive-letter path"
}

# bats test_tags=feature:windows-install
@test "windows: the whole scenario ran to its end with no failed check" {
  ran_clean
}

# bats test_tags=feature:windows-install,escape:6
@test "windows: the test workflow runs the quick tier on Windows for every push to main and pull request" {
  run python3 -I -c '
import re, sys
y = open(sys.argv[1]).read()
on = y[y.index("\non:"):y.index("\njobs:")]
job = re.search(r"\n  test:\n(.*?)(?=\n  [a-z-]+:\n|\Z)", y, re.S).group(1)
assert re.search(r"\n  push:\n    branches: \[main\]", on), "not on push to main"
assert re.search(r"\n  pull_request:", on), "not on pull requests"
assert re.search(r"os: \[[^]]*windows-latest", job), "no Windows runner in the test job"
assert re.search(r"run: test/run quick\n", job), "the test job does not run the quick tier"
print("ok")' "$REPO/.github/workflows/install.yml"
  assert_output "ok"
}
