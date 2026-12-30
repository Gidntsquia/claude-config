#!/usr/bin/env bats
# test/run itself, on a scratch project of three tests, and what CI does with it.
load helpers/common

# suite <line...>: the project's one .bats file
suite() { printf '%s\n' '#!/usr/bin/env bats' "$@" > test/a.bats; }
# scratch_runs: side by side, each on a copy of the project: every test passes, with a test over its limit, on a busy
# machine, and then the same again; one file edited (and broken); over the ceiling; two new tests with a looser aim and a
# map line for a missing file; a deleted test (and the test over its limit, on a quiet machine). Two of the runs make the
# static checks: the first and the edited file's.
scratch_runs() {
  local one='@test "one" { true; }' sleeper='@test "sleeper" { sleep 0.1; }' new='@test "three is new" { true; }'
  local p="$BATS_TEST_TMPDIR/p" py="$BATS_TEST_TMPDIR/py"
  # with bats these runs start 479 programs, without it 191 (on a Mac), and on Windows the test took 14 s with it
  if on_windows; then export TEST_DRIVER=drive; fi
  # the linters come from the real home's uv cache, as in helpers/stories.bash: an empty one downloads them again
  if [ -z "${UV_CACHE_DIR:-}" ] && command -v uv > /dev/null 2>&1; then
    UV_CACHE_DIR="$(HOME="$REAL_HOME" uv cache dir)"
    export UV_CACHE_DIR
  fi
  git_identity
  mkdir -p "$p/test" "$py"
  cd "$p" || return 1
  cp -R "$REPO/test/run" "$REPO/test/runner" test/
  cp "$REPO/ruff.toml" .
  # as in this repo: with the results folder ignored no pass was saved and nothing replayed
  printf '%s\n' /test/results/ __pycache__/ > .gitignore
  printf '#!/bin/bash\necho hi\n' > tool.sh
  # where the outer run found the linters, so that the inner ones do not start uvx to ask again
  [ ! -f "$REPO/test/results/linters" ] || {
    mkdir test/results
    cp "$REPO/test/results/linters" test/results/
  }
  printf 'def test_py():\n    pass\n' > test/test_x.py
  # pytest stands in: the real one is started by the run this test is part of
  printf 'def main(args, plugins=None):\n    print("1 passed in 0.01s")\n    return 0\n' > "$py/pytest.py"
  export PYTHONPATH="$py" TEST_INNER_RUN=1 TMPDIR="$BATS_TEST_TMPDIR" CI=
  printf '%s\n' 'test 0.05' 'aim_test 1' > test/limits.txt
  printf '%s\n' 'tool.sh test/a.bats:one' 'ruff.toml test/test_x.py' '.gitignore -' > test/map.txt
  suite "$one" "$sleeper"
  echo 3 > test/ceiling.txt
  git init -q -b main --template= # no sample hooks to copy five times
  git add .
  git commit -qm start
  git update-ref refs/remotes/origin/main HEAD
  mkdir -p test/results
  echo "the last full run" > test/results/last-run.log
  local copy
  for copy in touched unknown over new lowered; do cp -R "$p" "$p-$copy" & done
  wait
  (
    TEST_RUN_BUSY=1 step same bash test/run --all
    cp test/results/last-times.tsv "$BATS_TEST_TMPDIR/times"
    step again bash test/run --all
  ) &
  ( # what changed is read from the tree of the last full pass
    cd "$p-touched" && echo 'if then' > tool.sh
    git rev-parse 'HEAD^{tree}' > test/results/last-pass
    step touched bash test/run
  ) &
  ( # a path under no line of the map: count.py alone says what would start
    cd "$p-unknown" && : > new.txt
    printf '%s\n' tool.sh new.txt > "$BATS_TEST_TMPDIR/changed"
    mkdir "$BATS_TEST_TMPDIR/count"
    TEST_CHANGED="$BATS_TEST_TMPDIR/changed" step unknown python3 test/runner/count.py "$BATS_TEST_TMPDIR/count"
  ) &
  ( # three shell files pass, then the one a.sh sources changes
    mkdir "$BATS_TEST_TMPDIR/passed" && cd "$BATS_TEST_TMPDIR/passed" || exit 1
    printf '%s\n' a.sh b.sh lib.sh > shell
    echo '. ./lib.sh' > a.sh
    echo 'echo lib.sh' > b.sh
    echo 'x=1' > lib.sh
    python3 "$REPO/test/runner/unchanged.py" kept v1 keys shell < shell > first
    mv keys kept
    echo 'x=2' > lib.sh
    python3 "$REPO/test/runner/unchanged.py" kept v1 keys shell < shell > second
  ) &
  new=("$one" "$sleeper" "$new" '# why: bug 12 it broke' '@test "four has a reason" { true; }')
  (
    cd "$p-over" && suite "${new[@]}"
    step over bash test/run --test one
  ) &
  (
    cd "$p-new" && suite "${new[@]}"
    echo 5 > test/ceiling.txt
    echo 'aim_test 2' >> test/limits.txt
    echo 'tool.sh test/gone.bats' >> test/map.txt
    step new bash test/run --test three
  ) &
  (
    cd "$p-lowered" && suite "$sleeper"
    TEST_RUN_BUSY=0 step lowered bash test/run --test sleeper
  ) &
  wait
}

# why: branch test/run:ceiling
@test "smoke test-runner: a test over the ceiling fails the run, a deleted one lowers it, and a new one says why it is there" {
  temp_home
  scratch_runs
  saw same
  assert_success
  a_line '^PASS 3 tests$'
  # why: branch test/runner/times.py:judge (a test over its limit warns on a busy machine and fails by name on a quiet one)
  a_line '^WARN sleeper: took [0-9.]+ s, over its limit of 0.05 s'
  a_line '^slowest: [0-9]+ ms  (one|sleeper)$'
  # why: branch test/runner/times.py:end (the processes a run started stand beside its seconds, and each test's ms are kept)
  a_line '^time: [0-9.]+ s; load ([0-9.]+ per core|unknown), (AC power|battery power|power source unknown), Low Power Mode (on|off|unknown): (quiet|busy); ([0-9]+ processes|processes unknown)$'
  local row tab=$'\t' rows=0 sleepers=0
  while IFS= read -r row; do
    [[ ! $row =~ ^[0-9].*test/a.bats ]] || rows=$((rows + 1))
    [[ ! $row =~ ^[0-9]*${tab}[0-9-]*${tab}test/a.bats${tab}sleeper$ ]] || sleepers=$((sleepers + 1))
  done < "$BATS_TEST_TMPDIR/times"
  assert_equal "$rows $sleepers" "2 1"
  refute_output --partial aim # the aims are the worker's hook's to speak of (agents/worker/wait.py)
  a_line '^tests: 3 of 3; added 0, deleted 0, ceiling same$'
  a_line '^shellcheck: 0 of [0-9]+ shell files, those that differ from origin/main:$'
  # why: branch test/run:replay (the same files on the same day print the saved pass and run nothing)
  saw again
  assert_success
  a_line '^PASS 3 tests$'
  a_line '^replayed from [0-9:]+ [AP]M ET'
  no_line '^shellcheck'
  # why: branch test/runner/count.py:touched (a plain run starts what test/map.txt gives for the changed files)
  saw touched
  assert_failure 1
  a_line '^ran: [0-9]+ ms  one$'
  no_line 'sleeper'
  a_line '^shellcheck: 1 shell files, those that changed: tool.sh$'
  a_line '^FAIL bash -n tool.sh$'
  a_line '^ran 1 of 3 local tests; --all runs the rest$'
  saw unknown # a path under no line of the map starts every test
  assert_success
  assert_equal "$(< "$BATS_TEST_TMPDIR/count/ran-line")" "ran 3 of 3 local tests; --all runs the rest"
  # why: branch test/runner/unchanged.py:main (shellcheck reads a file again when it or one it sources has changed)
  assert_equal "$(< "$BATS_TEST_TMPDIR/passed/first")" $'a.sh\nb.sh\nlib.sh'
  assert_equal "$(< "$BATS_TEST_TMPDIR/passed/second")" $'a.sh\nlib.sh'
  saw over
  assert_failure 1
  a_line '^FAIL tests 5 over ceiling 3: delete a test or ask the user to raise test/ceiling.txt$'
  saw new
  assert_failure 1
  a_line '^FAIL three is new: new since origin/main'
  refute_output --partial "four has a reason"
  a_line '^FAIL test/ceiling.txt is 5, and 3 on origin/main: only the user raises it$'
  a_line '^failed: three is new: new since origin/main'
  # why: branch test/runner/count.py:looser (an aim is the user's to raise, like a limit)
  a_line '^FAIL test/limits.txt: aim_test is 2.0, and 1 on origin/main: only the user raises it$'
  # why: branch test/runner/count.py:map_faults
  a_line '^FAIL test/map.txt line 4 \(tool.sh\): no such test file: test/gone.bats$'
  a_line '^FAIL 4 of 1$'
  a_line '^tests: 5 of 5; added 2, deleted 0, ceiling raised from 3$'
  saw lowered
  assert_failure 1
  a_line '^ceiling lowered to 2$'
  a_line '^FAIL sleeper: took [0-9.]+ s, over its limit of 0.05 s'
  a_line '^failed: sleeper: took'
  a_line '^FAIL 1 of 1$'
  a_line '^tests: 2 of 2; added 0, deleted 1, ceiling same$'
  assert_equal "$(< "$BATS_TEST_TMPDIR/p-lowered/test/ceiling.txt")" 2
  # why: branch test/run:main (only an --all run is kept: the log still holds what it held before the other runs)
  local copy
  for copy in touched new; do
    assert_equal "$(< "$BATS_TEST_TMPDIR/p-$copy/test/results/last-run.log")" "the last full run"
  done
  # shellcheck disable=SC2034  # a_line reads it
  IFS= read -r -d '' output < "$BATS_TEST_TMPDIR/p/test/results/last-run.log" || true
  a_line '^PASS 3 tests$'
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
  ln -s "$FIX/stand-ins/gh-run-7" "$TEST_HOME/bin/gh" # a link: a newly written executable starts slowly on macOS
  export GH_DIR="$TEST_HOME" GH_REPO=o/r PATH="$TEST_HOME/bin:$PATH"
  printf '%s\t%s\t%s\n' "test (macos-15)" cancelled 9 > "$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "not rerun: run 7 has no macOS job cancelled before its first step"
  printf '%s\t%s\t%s\n' "test (ubuntu-latest)" success 14 "test (macos-15)" cancelled 0 > "$GH_DIR/jobs"
  run bash "$REPO/.github/scripts/rerun-mac.sh" 7
  assert_output "rerun: run 7 attempt 2, 1 macOS job(s) had no runner"
  assert_equal "$(< "$GH_DIR/calls")" "run rerun 7 --failed --repo o/r"
}
