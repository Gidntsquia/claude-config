#!/usr/bin/env bats
# `test/run --only` and the release tools beside the runner (bin/release/faults, repeat, trust-report).
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner
@test "test/run --only: runs the tests of that feature and no others" {
  mfile a.bats feature:x true
  mfile b.bats feature:y false
  features_are "x | one" "y | two"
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

# bats test_tags=feature:test-runner
@test "bin/release/faults: fewer than three faults, a patch that edits tests and one that does not apply all fail" {
  fault_repo
  fault edits-test "case a.bats" "case b" test/quick/a.bats
  printf -- '--- a/app.sh\n+++ b/app.sh\n@@ -1 +1 @@\n-nothing like this\n+x\n' >"$R/test/faults/x/stale.patch"
  tool faults --release x
  assert_failure 1
  assert_line "error x/edits-test: a fault may not edit test/"
  assert_output --partial "error x/stale: the patch does not apply"
  assert_line "short x: 2 of 3 faults planted"
  assert_equal "$(last_line)" "caught 0 of 2"
}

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
@test "bin/release/repeat: with no TEST_SEED it picks a seed and prints it" {
  put a.bats true
  list
  tool repeat 1 --release
  assert_success
  assert_a_line_matches '^seed [0-9]+ \(1 runs; rerun the same orders with TEST_SEED=[0-9]+\)$'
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
@test "bin/release/repeat: no number, or a word for one, prints its usage and exits 2" {
  tool repeat
  assert_failure 2
  tool repeat many
  assert_failure 2
  assert_output --partial "usage: bin/release/repeat "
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
@test "test/run: pytest runs while the bats files do, and its result is printed after them" {
  mkdir -p "$R/skills/s/tests" "$BATS_TEST_TMPDIR/py/pytest"
  printf '# feature:%s\ndef test_one():\n    pass\n' x >"$R/skills/s/tests/test_s.py"
  : >"$BATS_TEST_TMPDIR/py/pytest/__init__.py"
  printf 'import os\nopen(os.environ["MARK"], "w").close()\nprint("1 passed in 0.01s")\n' >"$BATS_TEST_TMPDIR/py/pytest/__main__.py"
  # the bats test passes only once pytest has started
  put a.bats "python3 -c 'import os, threading, time; end = time.time() + 20; [threading.Event().wait(0.1) for _ in iter(lambda: os.path.exists(os.environ[\"MARK\"]) or time.time() > end, True)]; assert os.path.exists(os.environ[\"MARK\"])'"
  suite PYTHONPATH="$BATS_TEST_TMPDIR/py" MARK="$BATS_TEST_TMPDIR/mark" --
  assert_success
  assert_equal "$(last_line)" "PASS 2 tests"
  assert_equal "$(printf '%s\n' "$output" | grep -n -e '^ok 1 case' -e '^== pytest' | sed 's/^[0-9]*://' | tr '\n' ',')" "ok 1 case,== pytest,"
}

# bats test_tags=feature:test-runner
@test "bin/release/repeat <n> <files>: adds up the runs of several result files against the planned number" {
  printf '# shard\nrun 1 seed 1: PASS 4 tests\nrun 2 seed 2: PASS 4 tests\nagreed 2 of 2\n' >"$BATS_TEST_TMPDIR/one"
  printf 'run 1 seed 3: PASS 4 tests\n' >"$BATS_TEST_TMPDIR/two"
  tool repeat 3 "$BATS_TEST_TMPDIR/one" "$BATS_TEST_TMPDIR/two"
  assert_success
  assert_equal "$(last_line)" "agreed 3 of 3"
  tool repeat 4 "$BATS_TEST_TMPDIR/one" "$BATS_TEST_TMPDIR/two"
  assert_failure 1
  assert_equal "$(last_line)" "agreed 3 of 4"
  printf 'run 1 seed 4: FAIL 1 of 4 [x]\n' >"$BATS_TEST_TMPDIR/two"
  tool repeat 3 "$BATS_TEST_TMPDIR/one" "$BATS_TEST_TMPDIR/two"
  assert_failure 1
  assert_equal "$(last_line)" "agreed 2 of 3"
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: writes the five numbers between the marks and keeps the rest of TESTING.md" {
  mkdir -p "$R/test/results" "$R/test/machine"
  put a.bats true
  features_are "x | one" "y | two"
  printf '# %s file_tags=feature:x,escape:e1,standin:s1\n' bats >"$R/test/machine/m.bats"
  printf '# by hand, 11-27 on Test, commit abc\ncaught x/a\nmissed x/b\nshort y: 0 of 3 faults planted\ncaught 5 of 6\n' >"$R/test/results/faults.txt"
  printf '# by hand, 11-27 on Test, commit abc\nagreed 9 of 9\n' >"$R/test/results/repeat.txt"
  printf '# by hand, 11-27 on Test, commit abc\nred 1 of 1\n' >"$R/test/results/escapes.txt"
  printf 'above\n<!-- trust-report:start -->\nold\n<!-- trust-report:end -->\nbelow\n' >"$R/TESTING.md"
  tool trust-report
  assert_success
  run cat "$R/TESTING.md"
  assert_line "above"
  assert_line "below"
  [ "$(grep -c "^old$" "$R/TESTING.md")" = 0 ]
  assert_output --partial "| 1 of 2 features |"
  assert_output --partial "| 5 of 6 planted faults caught |"
  assert_output --partial "| 1 of 1 went red with the fix removed (1 have a test) |"
  assert_output --partial "| 9 of 9 shuffled runs agreed |"
  assert_output --partial "| 1 compared in the machine tier |"
  assert_output --partial "commit abc. Faults not caught: x/b y."
  assert_output --partial ". Measured: faults 11-27 on Test, commit abc; old bugs 11-27 on Test, commit abc; repeat 11-27 on Test, commit abc."
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: names each replayed bug with its test, and gives each feature its counts before and now" {
  mkdir -p "$R/test/results"
  put a.bats true
  put b.bats true
  features_are "x | one" "y | two" "z | three"
  printf '# by hand, 11-27 on Test, commit abc\nrow e1: 2 FAIL line(s)\nbug e1 | the clock ran backwards | clock: it counts forwards\nred 1 of 1\n' >"$R/test/results/escapes.txt"
  printf '# a comment\nx | 7 | 3\ny | in x | 0\n' >"$R/test/results/before.txt"
  printf '<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  tool trust-report
  assert_success
  assert_line "| the clock ran backwards | clock: it counts forwards |"
  assert_line "| x | 7 | 3 | 2 | z | 0 | 0 | 0 |"
  assert_line "| y | in x | 0 | 0 | | | | |"
}

# bats test_tags=feature:test-runner
@test "bin/release/repeat <n> <files> with REPEAT_RECORD keeps each system's sum, and the trust report gives each system a row with its commit" {
  put a.bats true
  list
  printf 'run 1 seed 1: PASS 4 tests\nrun 2 seed 2: PASS 4 tests\n' >"$BATS_TEST_TMPDIR/one"
  tool repeat REPEAT_RECORD=macOS REPEAT_NOTE="CI run 7, 11-27, commit abc" -- 2 "$BATS_TEST_TMPDIR/one"
  assert_success
  assert_equal "$(last_line)" "agreed 2 of 2"
  assert_equal "$(head -n 1 "$R/test/results/repeat-macOS.txt")" "# bin/release/repeat 2, CI run 7, 11-27, commit abc"
  printf 'run 1 seed 1: PASS 4 tests\nrun 2 seed 2: FAIL 2 of 4 [x: the late one;y: a | b;]\nrun 3 seed 3: FAIL 1 of 4 [x: the late one;]\n' >"$BATS_TEST_TMPDIR/short"
  tool repeat REPEAT_RECORD=Ubuntu REPEAT_NOTE="CI run 7, 11-27, commit abc" -- 3 "$BATS_TEST_TMPDIR/short"
  assert_failure
  printf '<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  tool trust-report
  assert_success
  assert_output --partial "| Repeated runs, Ubuntu (\`bin/release/repeat <n>\`) | a test that passes only sometimes, or only in one order, is found before you are | agreed 1 of 3 at abc (failed: x: the late one; y: a / b) |"
  assert_output --partial "| Repeated runs, macOS (\`bin/release/repeat <n>\`) | a test that passes only sometimes, or only in one order, is found before you are | agreed 2 of 2 at abc |"
  assert_output --partial "repeat on macOS CI run 7, 11-27, commit abc"
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: repeated runs that all failed the same way are shown as failed" {
  put a.bats true
  list
  mkdir -p "$R/test/results"
  printf '# by hand, 11-27 on Test, commit abc\nrun 1 seed 1: FAIL 1 of 4 [x]\nrun 2 seed 2: FAIL 1 of 4 [x]\nagreed 2 of 2\n' >"$R/test/results/repeat.txt"
  printf '<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  tool trust-report
  assert_success
  assert_output --partial "| 2 of 2 shuffled runs agreed (2 of the runs failed) |"
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: the three tables come first and the line saying when each was measured comes last" {
  mkdir -p "$R/test/results"
  put a.bats true
  features_are "x | one"
  printf '# by hand, 11-27 on Test, commit abc\nbug e1 | the clock ran backwards | clock: it counts forwards\nred 1 of 1\n' >"$R/test/results/escapes.txt"
  printf 'x | 7 | 3\n' >"$R/test/results/before.txt"
  printf '# Testing\n<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  tool trust-report
  assert_success
  run grep -n '^| Piece \|^| Old bug \|^| Feature | \|^Written by \|^<!-- trust-report:end' "$R/TESTING.md"
  assert_equal "$(printf '%s\n' "$output" | sed 's/^[0-9]*:\(.\{9\}\).*/\1/' | tr '\n' ',')" "| Piece |,| Old bug,| Feature,Written b,<!-- trus,"
  assert_equal "$(sed -n 3p "$R/TESTING.md")" "| Piece | Why it is kept | Today |"
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: one line gives the tests per 1,000 lines of code beside six bats projects" {
  put a.bats true
  put b.bats true
  list
  printf '# Testing\n<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  tool trust-report TRUST_CODE_LINES=500 --
  assert_success
  run grep -c 'per 1,000' "$R/TESTING.md"
  assert_output 1
  run grep -A1 'per 1,000' "$R/TESTING.md"
  assert_equal "$(printf '%s\n' "$output" | sed 's/^Written by .*/Written by/' | tr '\n' ',')" "2 tests, 4 per 1,000 lines of code; six bats projects have 53–112.,Written by,"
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
@test "weekly repeat job: a shard that dies before finishing leaves no old result to upload" {
  mkdir -p "$R/test/results"
  echo "run 1 seed 1: PASS 4 tests" >"$R/test/results/repeat.txt"
  printf '#!/bin/bash\nexit 137\n' >"$R/bin/release/repeat"
  chmod +x "$R/bin/release/repeat"
  run_step "bin/release/repeat 30"
  assert_failure
  assert_file_not_exist "$R/test/results/repeat.txt"
}

# bats test_tags=feature:test-runner
@test "bin/release/trust-report: a TESTING.md without the marks is left alone and exits 2" {
  list
  echo "mine" >"$R/TESTING.md"
  tool trust-report
  assert_failure 2
  assert_equal "$(cat "$R/TESTING.md")" "mine"
}
