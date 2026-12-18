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
@test "test/run: a quick file with a heavy line is left out of a change run and counted, unless it changed itself" {
  change_repo
  light h.bats alpha
  { echo "# heavy: it starts the runner"; cat "$R/test/quick/h.bats"; } >"$R/h" && mv "$R/h" "$R/test/quick/h.bats"
  heavy a.bats alpha 2
  g add -A; g commit -qm heavy
  echo "case: its feature is touched"
  echo two >"$R/src/alpha/a.sh"
  suite
  assert_success
  assert_line "left out: 3 heavy tests of alpha: test/run --only alpha"
  assert_equal "$(ran)" "test/quick/a.bats test/quick/core.bats "
  echo "case: --only, CI=true and --release run it"
  suite --only alpha
  assert_success
  assert_equal "$(last_line)" "PASS 4 tests"
  suite CI=true --
  assert_equal "$(ran)" "test/quick/a.bats test/quick/b.bats test/quick/core.bats test/quick/h.bats "
  suite -- quick --release
  assert_equal "$(ran)" "test/quick/a.bats test/quick/b.bats test/quick/core.bats test/quick/h.bats "
  echo "case: the file itself changed"
  g checkout -q -- src
  echo "# a comment" >>"$R/test/quick/h.bats"
  suite
  assert_equal "$(ran)" "test/quick/core.bats test/quick/h.bats "
  assert_equal "$(printf '%s\n' "$output" | grep -c '^left out: ')" 0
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
@test "test/run: no local run fails on time; a slow test and file print slow lines, and fail only with CI=true" {
  change_repo
  mfile slow.bats feature:gamma "python3 -c 'import threading; threading.Event().wait(1.3)'"
  g add -A; g commit -qm slow
  echo "case: a change run over every limit"
  suite TEST_MAX_RUN_S=0 TEST_MAX_TEST_S=1 TEST_MAX_FILE_S=0
  assert_success
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^slow: case slow.bats [1-9]\.[0-9] s$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^slow: test/quick/slow.bats [0-9]+ s$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -c '^FAILED')" 0
  # bash 3.2 (macOS) times a file in whole seconds: slow.bats may read 1.0 to 3.0 and tie with the other file,
  # so the line is held to naming it among the slowest, not to its place or its tenths
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^time: [0-9]+\.[0-9] s; slowest: (test/quick/[a-z.]+ [0-9]+\.[0-9], )?test/quick/slow\.bats [0-9]+\.[0-9](, |$)')" 1
  assert_equal "$(last_line)" "PASS 2 tests"
  echo "case: CI=true"
  suite TEST_MAX_RUN_S=0 TEST_MAX_TEST_S=1 TEST_MAX_FILE_S=0 CI=true
  assert_failure
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^FAILED gamma: case slow.bats took [1-9]\.[0-9] s \(limit 1 s\)$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -cE '^FAILED time: test/quick/slow.bats took [0-9]+ s \(limit 0 s\)$')" 1
  assert_equal "$(printf '%s\n' "$output" | grep -c '^slow: ')" 0
}

# cached: the `cached:` line's number; `ran` (above) the files that were started
cached() { printf '%s\n' "$output" | sed -n 's/^cached: \([0-9]*\) files$/\1/p'; }

# bats test_tags=feature:test-runner
@test "test/run: a file put back as it was is not run again; the last six passes of a test file are kept" {
  change_repo
  own "alpha | A | src/alpha/ src/extra/" "beta | B | src/beta.sh" "gamma | C | src/gamma/"
  g add -A; g commit -qm own
  local on="TEST_CACHE=1 TEST_ENGINE=fast" n
  for n in 1 2 3 4 5 6 7; do
    echo "$n" >"$R/src/alpha/a.sh"
    suite $on
    assert_success
  done
  echo "case: one of the last six"
  echo 2 >"$R/src/alpha/a.sh"
  suite $on
  assert_equal "$(ran)" ""
  assert_equal "$(last_line)" "PASS 2 tests"
  echo "case: one before those"
  echo 1 >"$R/src/alpha/a.sh"
  suite $on
  assert_equal "$(ran)" "test/quick/a.bats "
  assert_equal "$(grep -c '^test/quick/a.bats' "$R/test/results/cache.txt")" 6
  assert_equal "$(grep -c '^test/quick/core.bats' "$R/test/results/cache.txt")" 1
}

# bats test_tags=feature:test-runner
@test "test/run: a change run does not start a quick file that passed with the same inputs, and says how many" {
  change_repo
  mkdir -p "$R/test/fixtures"; echo one >"$R/test/fixtures/f.txt"
  # here gamma has a path of its own: a feature that claims none (`-`) has the whole repo as its input (last case)
  own "alpha | A | src/alpha/ src/extra/" "beta | B | src/beta.sh" "gamma | C | src/gamma/"
  g add -A; g commit -qm fixtures
  local on="TEST_CACHE=1 TEST_ENGINE=fast"
  echo "case: first run"
  suite $on
  assert_success
  assert_equal "$(cached)" 0
  assert_equal "$(ran)" "test/quick/core.bats "
  echo "case: second run, nothing changed"
  suite $on
  assert_success
  assert_equal "$(cached)" 1
  assert_equal "$(ran)" ""
  assert_equal "$(last_line)" "PASS 1 tests"
  echo "case: a file under alpha's prefix changed"
  echo two >"$R/src/alpha/a.sh"
  suite $on
  assert_equal "$(cached)" 1
  assert_equal "$(ran)" "test/quick/a.bats "
  assert_equal "$(last_line)" "PASS 2 tests"
  suite $on
  assert_equal "$(cached)" 2
  assert_equal "$(ran)" ""
  echo "case: the same file changed again"
  echo three >"$R/src/alpha/a.sh"
  suite $on
  assert_equal "$(cached)" 1
  assert_equal "$(ran)" "test/quick/a.bats "
  echo "case: a new file under alpha's prefix"
  echo new >"$R/src/alpha/new.sh"
  suite $on
  assert_equal "$(ran)" "test/quick/a.bats "
  echo "case: a fixture changed"
  echo two >"$R/test/fixtures/f.txt"
  suite $on
  assert_equal "$(cached)" 0
  assert_equal "$(ran)" "test/quick/a.bats test/quick/core.bats "
  echo "case: the test file itself changed"
  echo "# a comment" >>"$R/test/quick/core.bats"
  suite $on
  assert_equal "$(cached)" 1
  assert_equal "$(ran)" "test/quick/core.bats "
  echo "case: a failing file is never kept"
  printf '# core\n# bats file_%s=feature:gamma\n@%s "bad" {\n  false\n}\n' tags test >"$R/test/quick/bad.bats"
  suite $on
  assert_failure
  suite $on
  assert_failure
  assert_equal "$(ran)" "test/quick/bad.bats "
  rm "$R/test/quick/bad.bats"
  echo "case: a feature that claims no path is run again after any change"
  own "alpha | A | src/alpha/ src/extra/" "beta | B | src/beta.sh" "gamma | C | -"
  suite $on
  suite $on
  assert_equal "$(ran)" ""
  echo two >"$R/docs/page.md"
  suite $on
  assert_equal "$(ran)" "test/quick/core.bats "
  echo "case: TEST_CACHE=0, CI=true and --release never use it"
  local how
  for how in "TEST_CACHE=0 TEST_ENGINE=fast" "TEST_CACHE=1 TEST_ENGINE=fast CI=true" "TEST_CACHE=1 TEST_ENGINE=fast -- quick --release"; do
    echo "case: $how"
    # shellcheck disable=SC2086
    suite $how
    assert_success
    assert_equal "$(cached)" ""
    assert_equal "$(printf '%s\n' "$output" | grep -c '^-- test/quick/core.bats')" 1
  done
}

# bats test_tags=feature:test-runner
@test "test/run: a change run starts the changed test file, then the touched feature's files, then the core files" {
  change_repo
  light a2.bats alpha
  tagged core2.bats gamma 1
  g add -A; g commit -qm more
  echo two >"$R/src/alpha/a.sh"
  echo "# a comment" >>"$R/test/quick/b.bats"
  mkdir -p "$R/test/results"
  printf '900 test/quick/a.bats\n100 test/quick/a2.bats\n50 test/quick/core.bats\n10 test/quick/core2.bats\n5 test/quick/b.bats\n' >"$R/test/results/file-ms.txt"
  suite
  assert_success
  assert_equal "$(printf '%s\n' "$output" | sed -n 's/^-- test\/quick\/\([a-z0-9]*\)\.bats .*/\1/p' | tr '\n' ' ')" "b a2 a core2 core "
}

# bats test_tags=feature:test-runner
@test "test/run machine --touched runs the machine files of the features the branch changed, --untouched the others" {
  change_repo
  heavy ha.bats alpha 1
  heavy hb.bats beta 2
  heavy hc.bats gamma 1
  g add -A; g commit -qm heavy
  local base; base="$(g rev-parse HEAD)"
  echo two >"$R/src/alpha/a.sh"; g add -A; g commit -qm "alpha changed"
  mran() { printf '%s\n' "$output" | sed -n 's/^-- test\/machine\/\([a-z]*\)\.bats .*/\1/p' | sort | tr '\n' ' '; }
  echo "case: touched"
  suite -- machine --release --touched "$base"
  assert_success
  assert_line "touched: alpha"
  assert_equal "$(mran)" "ha "
  assert_equal "$(last_line)" "PASS 1 tests"
  echo "case: untouched"
  suite -- machine --release --untouched "$base"
  assert_success
  assert_equal "$(mran)" "hb hc "
  assert_equal "$(last_line)" "PASS 3 tests"
  echo "case: a changed machine file is touched itself"
  echo "# a comment" >>"$R/test/machine/hc.bats"; g add -A; g commit -qm "hc changed"
  suite -- machine --release --touched "$base"
  assert_equal "$(mran)" "ha hc "
  echo "case: a change to the runner makes every file touched"
  mkdir -p "$R/test/helpers"; echo "# x" >"$R/test/helpers/x.bash"; g add -A; g commit -qm "helper"
  suite -- machine --release --touched "$base"
  assert_success
  assert_line "touched: every file (the change holds test/run, test/lib/, test/helpers/ or .github/)"
  assert_equal "$(mran)" "ha hb hc "
  suite -- machine --release --untouched "$base"
  assert_success
  assert_equal "$(mran)" ""
  assert_equal "$(last_line)" "PASS 0 tests"
  echo "case: a base git does not know"
  suite -- machine --release --touched no-such-ref
  assert_success
  assert_equal "$(mran)" "ha hb hc "
  echo "case: --touched is for the machine tier"
  suite -- quick --touched "$base"
  assert_failure 2
}

# bats test_tags=feature:test-runner
@test "test/run: a quick file that never ends is killed at the time limit and fails, and the files after it still run" {
  change_repo
  printf '# bats test_%s=feature:alpha\n@%s "stuck" {\n  echo "$$" >"%s/stuck.pid"; tail -f /dev/null\n}\n' tags test "$R" >"$R/test/quick/a.bats"
  g add -A; g commit -qm stuck
  echo two >"$R/src/alpha/a.sh"
  local start=$SECONDS
  suite TEST_FILE_TIMEOUT=1
  assert_failure
  assert_output --partial "FAILED alpha: test/quick/a.bats: took longer than 1 s and was killed"
  assert_equal "$(ran)" "test/quick/a.bats test/quick/core.bats "
  [ $((SECONDS - start)) -lt 30 ] || fail "the run waited for the stuck file"
  run kill -0 "$(cat "$R/stuck.pid")"
  assert_failure
}
