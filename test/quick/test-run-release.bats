#!/usr/bin/env bats
# heavy: 1.4 s, each test a run or more of the whole runner
# What keeps the suite fast: the long commands run only with --release (or in CI), a quick test or file over its
# time limit fails the run, and the files run one at a time.
# Each case runs a copy in a scratch repo that holds only the test files the case writes, so nothing here runs the
# real suite. The planted bad lines are built from pieces: the lint reads this file too.

load ../helpers/common
load ../helpers/test-run

# waits <seconds>: a test body that takes that long (the lint refuses the usual word for it)
waits() { printf "python3 -c 'import threading; threading.Event().wait(%s)'" "$1"; }

# bats test_tags=feature:test-runner
@test "test/run: all, machine and docker without --release print release-only and exit 2, starting nothing" {
  local t
  mkdir -p "$R/test/machine" "$R/test/docker"
  put a.bats 'touch "$BATS_TEST_DIRNAME/../../ran"'
  cp "$R/test/quick/a.bats" "$R/test/machine/a.bats"
  cp "$R/test/quick/a.bats" "$R/test/docker/a.bats"
  for t in all machine docker; do
    echo "case: $t"
    suite "$t"
    assert_failure 2
    assert_output "release-only: add --release"
    assert_file_not_exist "$R/ran"
  done
}

# bats test_tags=feature:test-runner
@test "bin/release/faults and repeat without --release print release-only and exit 2, starting nothing" {
  fault_repo
  fault one "total 3" "total 4"
  put b.bats 'touch "$BATS_TEST_DIRNAME/../../ran"'
  local c
  for c in "faults" "faults x" "repeat 2"; do
    echo "case: $c"
    # shellcheck disable=SC2086
    tool $c
    assert_failure 2
    assert_output "release-only: add --release"
    assert_file_not_exist "$R/ran"
    assert_file_not_exist "$R/test/results/repeat.txt"
  done
  echo "case: CI=true repeat 1"
  tool repeat CI=true -- 1
  assert_success
  assert_equal "$(last_line)" "agreed 1 of 1"
}

# wsl_repo: a quick file, and a test/wsl file that leaves `ran` when it runs
wsl_repo() {
  mkdir -p "$R/test/wsl"
  put a.bats true
  printf '# bats file_%s=feature:x\n@%s "in wsl" {\n  touch "$BATS_TEST_DIRNAME/../../ran"\n}\n' tags test >"$R/test/wsl/real.bats"
}

# One inner run a test: on Windows three in one test took 15.2 s of its 15 s (run 50095495059).
# bats test_tags=feature:test-runner
@test "test/run wsl: release-only like docker" {
  wsl_repo
  suite wsl
  assert_failure 2
  assert_output "release-only: add --release"
  assert_file_not_exist "$R/ran"
}

# bats test_tags=feature:test-runner
@test "test/run wsl: is no part of all" {
  wsl_repo
  suite all --release
  assert_success
  assert_file_not_exist "$R/ran"
}

# bats test_tags=feature:test-runner
@test "test/run wsl: runs test/wsl with --release" {
  wsl_repo
  suite wsl --release
  assert_success
  assert_line "== wsl (1 files, 1 at a time)"
  assert_equal "$(last_line)" "PASS 1 tests"
  assert_file_exist "$R/ran"
}

# bats test_tags=feature:test-runner
@test "session-waits: a log's minutes go to local tests, CI, a background watch, the model, the user and a stop, and add up to the wall time" {
  local log="$BATS_TEST_TMPDIR/abcdef12-3456.jsonl"
  python3 - "$log" <<'PY'
import json, sys
t = [0]
def line(kind, content, **more):
    d = {"type": kind, "timestamp": "2026-12-17T12:%02d:%02dZ" % divmod(t[0], 60), "message": {"content": content}}
    d.update(more); return json.dumps(d) + "\n"
def use(i, cmd, bg=False): return [{"type": "tool_use", "id": i, "name": "Bash", "input": {"command": cmd, "run_in_background": bg}}]
def res(i): return [{"type": "tool_result", "tool_use_id": i, "content": "ok"}]
out = []
def at(s, *a, **k): t[0] = s; out.append(line(*a, **k))
at(0, "user", ".")
at(60, "assistant", use("a", "test/run --only x"))          # 1 min of model time
at(180, "user", res("a"))                                    # 2 min of local tests
at(180, "assistant", use("b", "gh run watch 5", bg=True))
at(181, "user", res("b"))                                    # started in the background: 1 s of model time
at(182, "assistant", use("c", "gh run view 5 --json jobs"))
at(242, "user", res("c"))                                    # 1 min of CI in the foreground
at(482, "user", "<task-notification><tool-use-id>b</tool-use-id></task-notification>")   # 4 min of CI watch
at(542, "user", "go on")                                     # 1 min the user took
at(1502, "assistant", [{"type": "text", "text": "back"}])   # a 16 min stop
at(1532, "assistant", use("d", "ls"))
at(1538, "user", res("d"))                                   # 6 s of another call
open(sys.argv[1], "w").write("".join(out) + "not json\n")
PY
  run "$REPO/bin/release/session-waits" "$log"
  assert_success
  assert_line "| Session | Wall | Local tests | GitHub CI | Sleeps | Other calls | Model | User idle | Gaps over 10 min |"
  assert_line "| abcdef12 | 25.6 | 2.0 | 5.0 | 0.0 | 0.1 | 1.5 | 1.0 | 16.0 |"
  run "$REPO/bin/release/session-waits" "$BATS_TEST_TMPDIR/none.jsonl"
  assert_failure 2
  # Git Bash hands Windows Python the path as C:/..., so only its last part is compared
  [[ "$output" == "session-waits: no such log: "*"/none.jsonl" ]] || { echo "$output"; false; }
}
