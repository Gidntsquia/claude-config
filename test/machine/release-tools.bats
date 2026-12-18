#!/usr/bin/env bats
# Moved here from test/quick/release-tools.bats: over 5 s there (docs/test-speed.md lists each test).
# `test/run --only` and the release tools beside the runner (bin/release/faults, repeat, trust-report).
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# bats test_tags=feature:test-runner,feature:release-tools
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

# bats test_tags=feature:test-runner,feature:release-tools
@test "weekly repeat job: passes at 300 passing runs on each system, fails when 300 failed the same way or a system is missing" {
  local i result os
  for result in "PASS 4 tests" "FAIL 1 of 4 [x]"; do
    for os in ubuntu-latest macos-15; do
      mkdir -p "$R/shards/repeat-$os-0"
      i=0
      : >"$R/shards/repeat-$os-0/repeat.txt"
      while [ "$i" -lt 300 ]; do i=$((i + 1)); echo "run $i seed $i: $result" >>"$R/shards/repeat-$os-0/repeat.txt"; done
    done
    run_step "bin/release/repeat 300 (add up each system's shards)"
    assert_line "ubuntu-latest: agreed 300 of 300"
    assert_line "macos-15: agreed 300 of 300"
    case "$result" in PASS*) assert_success ;; *) assert_failure ;; esac
  done
  i=0
  while [ "$i" -lt 300 ]; do i=$((i + 1)); echo "run $i seed $i: PASS 4 tests"; done >"$R/shards/repeat-ubuntu-latest-0/repeat.txt"
  rm -r "$R/shards/repeat-macos-15-0"
  run_step "bin/release/repeat 300 (add up each system's shards)"
  assert_failure
  assert_line "ubuntu-latest: agreed 300 of 300"
}

# bats test_tags=feature:test-runner
@test "test/run: with no seed a run of every file starts the largest test file first, so the longest one is not left running alone" {
  put a.bats "echo a >>\"\$ORDER\""
  put z.bats "echo z >>\"\$ORDER\""
  python3 -c 'import sys; open(sys.argv[1], "a").write("# padding\n" * 200)' "$R/test/quick/z.bats"
  suite ORDER="$BATS_TEST_TMPDIR/order" TEST_JOBS=1 CI=true --
  assert_success
  assert_equal "$(tr -d '\n' <"$BATS_TEST_TMPDIR/order")" "za"
}

# bats test_tags=feature:test-runner
@test "test/run: in a run of every file the one that took longest in the last run starts first, whatever its size, and each run records the times" {
  put a.bats "echo a >>\"\$ORDER\""
  put z.bats "echo z >>\"\$ORDER\""
  python3 -c 'import sys; open(sys.argv[1], "a").write("# padding\n" * 200)' "$R/test/quick/z.bats"
  mkdir -p "$R/test/results"
  printf '5000 test/quick/a.bats\n10 test/quick/z.bats\n70 test/quick/gone.bats\n' >"$R/test/results/file-ms.txt"
  suite ORDER="$BATS_TEST_TMPDIR/order" TEST_JOBS=1 CI=true --
  assert_success
  assert_equal "$(tr -d '\n' <"$BATS_TEST_TMPDIR/order")" "az"
  # this run's own times replace the old ones, and a file that is gone is dropped
  run cat "$R/test/results/file-ms.txt"
  assert_equal "${#lines[@]}" 2
  assert_a_line_matches '^[0-9]+ test/quick/a\.bats$'
  assert_a_line_matches '^[0-9]+ test/quick/z\.bats$'
  refute_output --partial "5000 test/quick/a.bats"
}

# bats test_tags=feature:test-runner,feature:release-tools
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
@test "test/run machine: pytest runs while the bats files do, and its result is printed after them" {
  mkdir -p "$R/skills/s/tests" "$BATS_TEST_TMPDIR/py/pytest" "$R/test/machine"
  printf '# feature:%s\ndef test_one():\n    pass\n' x >"$R/skills/s/tests/test_s.py"
  : >"$BATS_TEST_TMPDIR/py/pytest/__init__.py"
  printf 'import os\nopen(os.environ["MARK"], "w").close()\nprint("1 passed in 0.01s")\n' >"$BATS_TEST_TMPDIR/py/pytest/__main__.py"
  # the bats test passes only once pytest has started
  put a.bats "python3 -c 'import os, threading, time; end = time.time() + 20; [threading.Event().wait(0.1) for _ in iter(lambda: os.path.exists(os.environ[\"MARK\"]) or time.time() > end, True)]; assert os.path.exists(os.environ[\"MARK\"])'"
  mv "$R/test/quick/a.bats" "$R/test/machine/a.bats"
  suite PYTHONPATH="$BATS_TEST_TMPDIR/py" MARK="$BATS_TEST_TMPDIR/mark" -- machine --release
  assert_success
  assert_equal "$(last_line)" "PASS 2 tests"
  assert_equal "$(printf '%s\n' "$output" | grep -n -e '^ok 1 case' -e '^== pytest' | sed 's/^[0-9]*://' | tr '\n' ',')" "ok 1 case,== pytest,"
}
