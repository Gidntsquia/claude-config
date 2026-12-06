#!/usr/bin/env bats
# Moved here from test/quick/release-tools.bats: over 5 s there (docs/test-speed.md lists each test).
# `test/run --only` and the release tools beside the runner (bin/release/faults, repeat, trust-report).
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "bin/release/repeat: passing runs agree, each under its own seed, and the result is recorded" {
  put a.bats true
  list
  tool repeat TEST_SEED=40 -- 3 --release
  assert_success
  assert_line "seed 40 (3 runs; rerun the same orders with TEST_SEED=40)"
  assert_line "run 3 seed 42: PASS 1 tests"
  assert_equal "$(last_line)" "agreed 3 of 3"
  assert_equal "$(tail -n 1 "$R/test/results/repeat.txt")" "agreed 3 of 3"
}

# bats test_tags=feature:test-runner
@test "bin/release/repeat: one run that differs lowers the count, fails and names the test" {
  put a.bats 'echo >>"$MARKS"; [ "$(wc -l <"$MARKS")" -ne 2 ]'
  list
  tool repeat MARKS="$BATS_TEST_TMPDIR/marks" TEST_SEED=1 -- 3 --release
  assert_failure 1
  assert_line "run 2 seed 2: FAIL 1 of 1 [x: case;]"
  assert_equal "$(last_line)" "agreed 2 of 3"
}

# bats test_tags=feature:test-runner
@test "test/run: TEST_SEED decides the order of the files, is printed, and the same seed repeats it" {
  local f
  for f in a b c d e; do put "$f.bats" "echo $f >>\"\$ORDER\""; done
  list
  order() { rm -f "$BATS_TEST_TMPDIR/order"; suite ORDER="$BATS_TEST_TMPDIR/order" TEST_JOBS=1 TEST_SEED="$1" --; tr -d '\n' <"$BATS_TEST_TMPDIR/order"; }
  first="$(order 7)"
  rm -f "$BATS_TEST_TMPDIR/order"
  suite ORDER="$BATS_TEST_TMPDIR/order" TEST_JOBS=1 TEST_SEED=7 --
  assert_line "seed 7"
  assert_equal "$(tr -d '\n' <"$BATS_TEST_TMPDIR/order")" "$first"
  # some other seed gives another order (the first that does ends the search)
  other="$first"; for f in 1 2 3 4 5 6; do other="$(order "$f")"; [ "$other" = "$first" ] || break; done
  [ "$other" != "$first" ]
  suite TEST_SEED=seven --
  assert_failure 2
}

# workflow_step <step name>: the script of that step of the CI workflow, with its ${{ }} values replaced by 1
workflow_step() {
  python3 -c '
import re, sys
sys.stdout.reconfigure(newline="\n")   # Windows would write CR LF, which bash reads as part of a command
lines = open(sys.argv[1]).read().split("\n")
i = lines.index("      - name: " + sys.argv[2])
assert lines[i + 1] == "        run: |", lines[i + 1]
for line in lines[i + 2:]:
    if not line.startswith("          "):
        break
    print(re.sub(r"\$\{\{.*?\}\}", "1", line[10:]))' "$REPO/.github/workflows/install.yml" "$1"
}
# as GitHub runs a step on Linux when the job names no shell: bash -e, in the checkout
run_step() {
  workflow_step "$1" >"$BATS_TEST_TMPDIR/step.sh"
  run bash -c 'cd "$1" && PATH=/usr/bin:/bin bash -e "$2"' _ "$R" "$BATS_TEST_TMPDIR/step.sh"
}

# bats test_tags=feature:test-runner
@test "weekly repeat job: passes at 300 passing runs on each system, fails when 300 failed the same way or a system is missing" {
  local i result os
  for result in "PASS 4 tests" "FAIL 1 of 4 [x]"; do
    for os in ubuntu-latest macos-latest; do
      mkdir -p "$R/shards/repeat-$os-0"
      i=0
      : >"$R/shards/repeat-$os-0/repeat.txt"
      while [ "$i" -lt 300 ]; do i=$((i + 1)); echo "run $i seed $i: $result" >>"$R/shards/repeat-$os-0/repeat.txt"; done
    done
    run_step "bin/release/repeat 300 (add up each system's shards)"
    assert_line "ubuntu-latest: agreed 300 of 300"
    assert_line "macos-latest: agreed 300 of 300"
    case "$result" in PASS*) assert_success ;; *) assert_failure ;; esac
  done
  i=0
  while [ "$i" -lt 300 ]; do i=$((i + 1)); echo "run $i seed $i: PASS 4 tests"; done >"$R/shards/repeat-ubuntu-latest-0/repeat.txt"
  rm -r "$R/shards/repeat-macos-latest-0"
  run_step "bin/release/repeat 300 (add up each system's shards)"
  assert_failure
  assert_line "ubuntu-latest: agreed 300 of 300"
}

# bats test_tags=feature:test-runner
@test "test/run --only: runs the tests of that feature and no others" {
  mfile a.bats feature:x true
  mfile b.bats feature:y false
  features_are "x | one | -" "y | two | -"
  suite --only x
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
  suite --only y
  assert_failure 1
  suite --only nothing
  assert_failure 2
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: counts the faults the tests catch, names the missed one and leaves the repo as it was" {
  fault_repo
  fault wrong-total "total 3" "total 4"
  fault no-total 'echo "total 3"' ':'
  fault extra-gone '"extra"' '"gone"'
  before="$(g status --porcelain)$(g rev-parse HEAD)"
  tool faults --release x
  assert_failure 1
  assert_line "caught x/no-total"
  assert_line "caught x/wrong-total"
  assert_line "missed x/extra-gone"
  assert_equal "$(last_line)" "caught 2 of 3"
  assert_equal "$(g status --porcelain)$(g rev-parse HEAD)" "$before"
  assert_file_not_exist "$R/test/results/faults.txt"
}

# bats test_tags=feature:test-runner
@test "test/run: with no seed the largest test file starts first, so the longest one is not left running alone" {
  put a.bats "echo a >>\"\$ORDER\""
  put z.bats "echo z >>\"\$ORDER\""
  python3 -c 'import sys; open(sys.argv[1], "a").write("# padding\n" * 200)' "$R/test/quick/z.bats"
  suite ORDER="$BATS_TEST_TMPDIR/order" TEST_JOBS=1 --
  assert_success
  assert_equal "$(tr -d '\n' <"$BATS_TEST_TMPDIR/order")" "za"
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: writes test/results/fault-catches.txt, one line per fault with the tests that failed for it" {
  fault_repo
  printf '# bats file_%s=feature:x\n@%s "second line is extra" {\n  [ "$(bash "${BATS_TEST_DIRNAME}/../../app.sh" | sed -n 2p)" = extra ]\n}\n@%s "prints two lines" {\n  [ "$(bash "${BATS_TEST_DIRNAME}/../../app.sh" | wc -l)" -eq 2 ]\n}\n' tags test test >"$R/test/quick/b.bats"
  g add test && g commit -qm more
  fault wrong-total "total 3" "total 4"
  fault no-total 'echo "total 3"' ':'
  fault extra-gone '"extra"' '"gone"'
  tool faults --release
  assert_success
  run cat "$R/test/results/fault-catches.txt"
  assert_line "x/extra-gone: second line is extra"
  assert_line "x/no-total: case a.bats | prints two lines | second line is extra"
  assert_line "x/wrong-total: case a.bats"
  assert_equal "$(grep -c '^x/' "$R/test/results/fault-catches.txt")" 3
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: off macOS a fault missed while tests of its feature skip is listed mac-only and not counted" {
  fault_repo
  printf '# bats file_%s=feature:x\n@%s "second line is extra" {\n  skip "macOS only"\n}\n' tags test >"$R/test/quick/b.bats"
  g add test && g commit -qm more
  fault wrong-total "total 3" "total 4"
  fault no-total 'echo "total 3"' ':'
  fault extra-gone '"extra"' '"gone"'
  tool faults TEST_UNAME=Linux -- --release
  assert_success
  assert_line "mac-only x/extra-gone"
  assert_equal "$(printf '%s\n' "$output" | grep -c '^missed ')" 0
  assert_equal "$(last_line)" "caught 2 of 2"
  assert_equal "$(grep -c '^mac-only x/extra-gone$' "$R/test/results/faults.txt")" 1
  tool faults TEST_UNAME=Darwin -- --release
  assert_failure 1
  assert_line "missed x/extra-gone"
  assert_equal "$(last_line)" "caught 2 of 3"
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: off macOS a missed fault stays missed when no test of its feature skipped" {
  fault_repo
  fault wrong-total "total 3" "total 4"
  fault no-total 'echo "total 3"' ':'
  fault extra-gone '"extra"' '"gone"'
  tool faults TEST_UNAME=Linux -- --release
  assert_failure 1
  assert_line "missed x/extra-gone"
  assert_equal "$(last_line)" "caught 2 of 3"
}

# bats test_tags=feature:test-runner
@test "bin/release/faults: all caught exits 0 and a full run records the result" {
  fault_repo
  fault one "total 3" "total 4"
  fault two "total 3" "total 5"
  fault three "total 3" "sum 3"
  tool faults --release
  assert_success
  assert_equal "$(last_line)" "caught 3 of 3"
  assert_equal "$(tail -n 1 "$R/test/results/faults.txt")" "caught 3 of 3"
}
