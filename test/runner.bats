#!/usr/bin/env bats
# test/run itself, on a scratch project of three tests, and what CI does with it.
load helpers/common

# its runs: nothing changed and the same again, over the ceiling, two new tests, a deleted one, a slow test on a quiet
# and on a busy machine
# suite <line...>: the project's one .bats file
suite() { printf '%s\n' '#!/usr/bin/env bats' "$@" > test/a.bats; }
setup_file() {
  local one='@test "one" { true; }' two='@test "two" { true; }' new='@test "three is new" { true; }'
  temp_home "$BATS_FILE_TMPDIR/home"
  # the linters come from the real home's uv cache, as in helpers/stories.bash: an empty one downloads them again
  if command -v uv > /dev/null 2>&1; then
    UV_CACHE_DIR="$(HOME="$REAL_HOME" uv cache dir)"
    export UV_CACHE_DIR
  fi
  git_identity
  mkdir -p "$BATS_FILE_TMPDIR/p/test" "$BATS_FILE_TMPDIR/py"
  cd "$BATS_FILE_TMPDIR/p" || return 1
  cp -R "$REPO/test/run" "$REPO/test/runner" test/
  cp "$REPO/ruff.toml" .
  echo /test/results/ > .gitignore # as in this repo: with the folder ignored no pass was saved and nothing replayed
  printf '#!/bin/bash\necho hi\n' > tool.sh
  printf 'def test_py():\n    pass\n' > test/test_x.py
  # pytest stands in: the real one is started by the run this test is part of
  printf 'print("1 passed in 0.01s")\n' > "$BATS_FILE_TMPDIR/py/pytest.py"
  export PYTHONPATH="$BATS_FILE_TMPDIR/py" CI=
  suite "$one" "$two"
  echo 3 > test/ceiling.txt
  git init -q -b main
  git add .
  git commit -qm start
  git update-ref refs/remotes/origin/main HEAD
  step same test/run
  step again test/run
  suite "$one" "$two" "$new" '# why: bug 12 it broke' '@test "four has a reason" { true; }'
  step over test/run
  echo 5 > test/ceiling.txt
  step new test/run --test three
  suite "$one"
  echo 3 > test/ceiling.txt
  echo 'if then' > tool.sh
  step lowered test/run
  suite '# why: bug 13 it was slow' '@test "sleeper" { sleep 1.3; }'
  echo 'test 1' > test/limits.txt
  CI=true step quiet test/run --test sleeper
  TEST_RUN_BUSY=1 step busy test/run --test sleeper
}

# why: branch test/run:ceiling
@test "smoke test-runner: a test over the ceiling fails the run, a deleted one lowers it, and a new one says why it is there" {
  saw same
  assert_success
  a_line '^PASS 3 tests$'
  a_line '^slowest: [0-9]+ ms  (one|two)$'
  a_line '^time: [0-9.]+ s; load .* per core, .* power.*, Low Power Mode .*: (quiet|busy)$'
  a_line '^tests: 3 of 3; added 0, deleted 0, ceiling same$'
  a_line '^shellcheck: 0 of [0-9]+ shell files, those that differ from origin/main:$'
  # why: branch test/run:replay (the same files on the same day print the saved pass and run nothing)
  saw again
  assert_success
  a_line '^PASS 3 tests$'
  a_line '^replayed from [0-9:]+ [AP]M ET'
  no_line '^shellcheck'
  saw over
  assert_failure 1
  a_line '^FAIL tests 5 over ceiling 3: delete a test or ask the user to raise test/ceiling.txt$'
  saw new
  assert_failure 1
  a_line '^FAIL three is new: new since origin/main'
  refute_output --partial "four has a reason"
  a_line '^FAIL test/ceiling.txt is 5, and 3 on origin/main: only the user raises it$'
  a_line '^failed: three is new: new since origin/main'
  a_line '^FAIL 2 of 1$'
  a_line '^tests: 5 of 5; added 2, deleted 0, ceiling raised from 3$'
  saw lowered
  assert_failure 1
  a_line '^ceiling lowered to 2$'
  a_line '^FAIL bash -n tool.sh$'
  a_line '^tests: 2 of 2; added 0, deleted 1, ceiling same$'
  assert_equal "$(cat "$BATS_FILE_TMPDIR/p/test/ceiling.txt")" 2
  fhas "$BATS_FILE_TMPDIR/p/test/results/last-run.log" '^FAIL 3 of 2$' # the last full run, not the --test runs after it
  # why: branch test/runner/times.py:judge (a test over its limit fails by name on a quiet machine and warns on a busy one)
  saw quiet
  assert_failure 1
  a_line '^FAIL sleeper: took 1\.[0-9] s, over its limit of 1 s'
  a_line '^failed: sleeper: took'
  saw busy
  assert_success
  a_line '^WARN sleeper: took 1\.[0-9] s, over its limit of 1 s'
  a_line '^PASS 1 tests$'
}

# why: bug 6 (escape:6) the Windows CI job broke unseen because CI ran only at a release
@test "CI runs test/run on Windows, macOS and Linux for every push to main and pull request" {
  run python3 -I -c '
import re, sys
y = open(sys.argv[1], encoding="utf-8").read()
on = y[y.index("\non:"):y.index("\njobs:")]
jobs = dict(re.findall(r"\n  ([a-z-]+):\n(.*?)(?=\n  [a-z-]+:\n|\Z)", y[y.index("\njobs:"):], re.S))
assert re.search(r"\n  push:\n    branches: \[main\]", on), "not on push to main"
assert re.search(r"\n  pull_request:", on), "not on pull requests"
assert re.search(r"os: \[ubuntu[^]]*macos[^]]*windows", jobs["test"]), "the test job lacks a system"
assert sorted(jobs) == ["docker", "test", "wsl"], sorted(jobs)
for name, job in jobs.items():
    assert len(re.findall(r"test/run", job.split("steps:")[1])) == 1, name + " does not run test/run once"
    assert "timeout-minutes: 5\n" in job, name + " has no 5 minute limit"
print("ok")' "$REPO/.github/workflows/install.yml"
  assert_output "ok"
}

# why: branch .github/scripts/rerun-mac.sh:main
@test "smoke rerun-mac: only a macOS job cancelled before its first step is run again" {
  temp_home
  mkdir "$TEST_HOME/bin"
  cat > "$TEST_HOME/bin/gh" << 'SH'
#!/bin/bash
case "$1 $2" in
  "api repos/o/r/actions/runs/7") echo 1 ;;
  "api repos/o/r/actions/runs/7/jobs?per_page=100") cat "$GH_DIR/jobs" ;;
  "run rerun") echo "$*" >>"$GH_DIR/calls" ;;
esac
SH
  chmod +x "$TEST_HOME/bin/gh"
  export GH_DIR="$TEST_HOME" GH_REPO=o/r PATH="$TEST_HOME/bin:$PATH"
  printf '%s\t%s\t%s\n' "test (macos-15)" cancelled 9 > "$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  printf '%s\t%s\t%s\n' "test (ubuntu-latest)" success 14 "test (macos-15)" cancelled 0 > "$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "rerun: run 7 attempt 2, 1 macOS job(s) had no runner"
  assert_equal "$(cat "$GH_DIR/calls")" "run rerun 7 --failed --repo o/r"
}
