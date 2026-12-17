#!/usr/bin/env bats
# What a plain run holds: the core files and the quick files of the features the change touched. Each case runs a
# copy of the runner in a scratch repo (a git repo here, since the touched features come from `git status`).

load ../helpers/common
load ../helpers/test-run

# light <file> <id>: a quick file with one passing test of feature <id> and no `# core` line
light() { printf '# bats test_%s=feature:%s\n@%s "light %s" {\n  true\n}\n' tags "$2" test "$1" >"$R/test/quick/$1"; }
# heavy <file> <id> <count>: a machine file with <count> passing tests of feature <id>
heavy() {
  local i=0
  mkdir -p "$R/test/machine"; : >"$R/test/machine/$1"
  while [ "$i" -lt "$3" ]; do
    printf '# bats test_%s=feature:%s\n@%s "heavy %s" {\n  true\n}\n' tags "$2" test "$i" >>"$R/test/machine/$1"
    i=$((i + 1))
  done
}
# a committed repo: alpha's code is under src/alpha/, beta's is src/beta.sh, gamma claims no path
change_repo() {
  mkdir -p "$R/src/alpha" "$R/docs"
  echo one >"$R/src/alpha/a.sh"; echo one >"$R/src/beta.sh"; echo one >"$R/docs/page.md"
  tagged core.bats gamma 1
  light a.bats alpha
  light b.bats beta
  own "alpha | A | src/alpha/ src/extra/" "beta | B | src/beta.sh" "gamma | C | -"
  git init -q "$R"
  printf 'test/results/\n' >"$R/.gitignore"
  g add -A
  g commit -qm start
}
ran() { printf '%s\n' "$output" | sed -n 's/^-- \(test\/[a-z]*\/[a-z.]*\) .*/\1/p' | sort | tr '\n' ' '; }

# bats test_tags=feature:test-runner
@test "test/run: with nothing touched a plain run holds the core files and nothing else" {
  change_repo
  echo "case: a clean tree"
  suite
  assert_success
  assert_line "change run: the core files"
  assert_equal "$(ran)" "test/quick/core.bats "
  assert_equal "$(last_line)" "PASS 1 tests"
  echo "case: a path no feature claims"
  echo two >"$R/docs/page.md"
  suite
  assert_success
  assert_line "change run: the core files"
  assert_equal "$(ran)" "test/quick/core.bats "
}

# bats test_tags=feature:test-runner
@test "test/run: a change under a feature's path prefix adds that feature's quick files, and only those" {
  change_repo
  echo "case: a changed file"
  echo two >"$R/src/alpha/a.sh"
  suite
  assert_success
  assert_line "change run: the core files and the quick files of: alpha"
  assert_equal "$(ran)" "test/quick/a.bats test/quick/core.bats "
  assert_equal "$(last_line)" "PASS 2 tests"
  echo "case: a new file under the feature's second prefix, and a file that is a prefix itself"
  g checkout -q -- src
  mkdir -p "$R/src/extra"; echo new >"$R/src/extra/n.sh"; echo two >"$R/src/beta.sh"
  suite
  assert_success
  assert_line "change run: the core files and the quick files of: alpha beta"
  assert_equal "$(ran)" "test/quick/a.bats test/quick/b.bats test/quick/core.bats "
}

# bats test_tags=feature:test-runner
@test "test/run: a changed quick file runs itself" {
  change_repo
  echo "# a comment" >>"$R/test/quick/b.bats"
  suite
  assert_success
  assert_line "change run: the core files"
  assert_equal "$(ran)" "test/quick/b.bats test/quick/core.bats "
}

# bats test_tags=feature:test-runner
@test "test/run: a touched feature's machine tests are left out, on a line that says how to run them" {
  change_repo
  heavy a.bats alpha 2
  heavy b.bats beta 1
  g add -A; g commit -qm heavy
  echo two >"$R/src/alpha/a.sh"
  suite
  assert_success
  assert_line "left out: 2 heavy tests of alpha: test/run --only alpha"
  assert_equal "$(printf '%s\n' "$output" | grep -c '^left out: ')" 1
  assert_equal "$(ran)" "test/quick/a.bats test/quick/core.bats "
  echo "case: --only runs them"
  suite --only alpha
  assert_success
  assert_equal "$(last_line)" "PASS 3 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: CI=true and quick --release run every quick file, touched or not" {
  change_repo
  local how
  for how in "CI=true --" "quick --release" "--release"; do
    echo "case: $how"
    # shellcheck disable=SC2086
    suite $how
    assert_success
    assert_equal "$(ran)" "test/quick/a.bats test/quick/b.bats test/quick/core.bats "
    assert_equal "$(last_line)" "PASS 3 tests"
    assert_equal "$(printf '%s\n' "$output" | grep -c '^change run')" 0
  done
}

# bats test_tags=feature:test-runner
@test "test/run: pytest is not part of a plain run; --only and the machine tier run it" {
  change_repo
  mkdir -p "$R/skills/s/tests" "$BATS_TEST_TMPDIR/py/pytest"
  printf '# feature:%s\ndef test_one():\n    pass\n' gamma >"$R/skills/s/tests/test_s.py"
  : >"$BATS_TEST_TMPDIR/py/pytest/__init__.py"
  printf 'print("1 passed in 0.01s")\n' >"$BATS_TEST_TMPDIR/py/pytest/__main__.py"
  local how
  for how in "" "CI=true --"; do
    echo "case: plain $how"
    # shellcheck disable=SC2086
    suite PYTHONPATH="$BATS_TEST_TMPDIR/py" $how
    assert_success
    assert_equal "$(printf '%s\n' "$output" | grep -c '^== pytest')" 0
  done
  echo "case: --only"
  suite PYTHONPATH="$BATS_TEST_TMPDIR/py" -- --only gamma
  assert_success
  assert_line "== pytest"
  assert_equal "$(last_line)" "PASS 2 tests"
  echo "case: machine"
  suite PYTHONPATH="$BATS_TEST_TMPDIR/py" -- machine --release
  assert_success
  assert_line "== pytest"
  assert_equal "$(last_line)" "PASS 1 tests"
}

# bats test_tags=feature:test-runner
@test "test/run: the run limit is for a change run; a run of every quick file over TEST_MAX_RUN_S passes" {
  change_repo
  mfile slow.bats feature:gamma "python3 -c 'import threading; threading.Event().wait(2.2)'"
  g add -A; g commit -qm slow
  echo "case: a change run over the limit"
  suite TEST_MAX_RUN_S=1
  assert_failure
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^FAILED time: run took [0-9]+ s \(limit 1 s\)$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED')" 1
  local how
  for how in "CI=true --" "-- quick --release"; do
    echo "case: every quick file, $how"
    # shellcheck disable=SC2086
    suite TEST_MAX_RUN_S=1 $how
    assert_success
    assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED time: run')" 0
    assert_equal "$(last_line)" "PASS 4 tests"
  done
}
