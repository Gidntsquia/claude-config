#!/usr/bin/env bats
# test/run itself, on a scratch project of two tests, and what CI does with it.
load helpers/common

# suite <test text...>: the scratch project's one .bats file holds these tests
suite() { { printf '#!/usr/bin/env bats\n'; printf '%s\n' "$@"; } >test/a.bats; }
one='@test "one" { true; }'
two='@test "two" { true; }'
new='@test "three is new" { true; }'

setup_file() {
  temp_home "$BATS_FILE_TMPDIR/home"
  export GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid
  mkdir -p "$BATS_FILE_TMPDIR/p/test" "$BATS_FILE_TMPDIR/bin"; cd "$BATS_FILE_TMPDIR/p"
  cp "$REPO/test/run" test/run
  printf '#!/bin/bash\necho hi\n' >tool.sh
  printf 'def test_py():\n    pass\n' >test/test_x.py
  # pytest stands in: the real one is started by the run this test is part of
  mkdir "$BATS_FILE_TMPDIR/py"; printf 'print("1 passed in 0.01s")\n' >"$BATS_FILE_TMPDIR/py/pytest.py"
  export PYTHONPATH="$BATS_FILE_TMPDIR/py" CI=
  suite "$one" "$two"; echo 3 >test/ceiling.txt
  git init -q -b main; git add .; git commit -qm start; git update-ref refs/remotes/origin/main HEAD
  step same test/run
  suite "$one" "$two" "$new"
  step over test/run
  echo 4 >test/ceiling.txt
  step nowhy test/run --test three
  suite "$one" "$two" "# why: bug 12 it broke" "$new"
  step raised test/run --test three
  suite "$one"; echo 3 >test/ceiling.txt; echo 'if then' >tool.sh
  step lowered test/run
  cp test/ceiling.txt "$BATS_FILE_TMPDIR/ceiling"
}

# why: branch test/run:ceiling
@test "smoke test-runner: a test over the ceiling fails the run, a deleted one lowers it, and a new one says why it is there" {
  saw same; assert_success
  a_line '^PASS 3 tests$'; a_line '^time: [0-9.]+ s$'; a_line '^tests: 3 of 3; added 0, deleted 0, ceiling same$'
  saw over; assert_failure 1
  assert_output "FAIL tests 4 over ceiling 3: delete a test or ask the user to raise test/ceiling.txt"
  saw nowhy; assert_failure 1
  a_line '^FAIL three is new: new since origin/main'
  a_line '^FAIL 1 of 1$'
  saw raised; assert_success
  a_line '^tests: 4 of 4; added 1, deleted 0, ceiling raised from 3$'
  saw lowered; assert_failure 1
  a_line '^ceiling lowered to 2$'; a_line '^FAIL bash -n tool.sh$'
  a_line '^tests: 2 of 2; added 0, deleted 1, ceiling same$'
  assert_equal "$(cat "$BATS_FILE_TMPDIR/ceiling")" 2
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
  temp_home; mkdir "$TEST_HOME/bin"
  cat >"$TEST_HOME/bin/gh" <<'SH'
#!/bin/bash
case "$1 $2" in
  "api repos/o/r/actions/runs/7") echo 1 ;;
  "api repos/o/r/actions/runs/7/jobs?per_page=100") cat "$GH_DIR/jobs" ;;
  "run rerun") echo "$*" >>"$GH_DIR/calls" ;;
esac
SH
  chmod +x "$TEST_HOME/bin/gh"
  export GH_DIR="$TEST_HOME" GH_REPO=o/r PATH="$TEST_HOME/bin:$PATH"
  printf '%s\t%s\t%s\n' "test (macos-15)" cancelled 9 >"$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  printf '%s\t%s\t%s\n' "test (ubuntu-latest)" success 14 "test (macos-15)" cancelled 0 >"$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "rerun: run 7 attempt 2, 1 macOS job(s) had no runner"
  assert_equal "$(cat "$GH_DIR/calls")" "run rerun 7 --failed --repo o/r"
}
