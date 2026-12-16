#!/usr/bin/env bats
# bats file_tags=feature:test-runner
# test/lib/fastbats beside bats itself: bats gives the cases file the verdicts fastbats gives it (the quick file
# checks fastbats against the same list), and test/run uses bats in CI, for a release and when told to.
load ../helpers/common
load ../helpers/test-run


@test "bats gives every case the verdict fastbats gives it" {
  local bats f="test/fixtures/test-engine/cases.bats" theirs
  bats="$REPO/test/vendor/bats-core/bin/bats"
  [ -f "$bats" ] || bats="$(PATH="${PATH#"${BATS_LIBEXEC:-}:"}" command -v bats)"
  cd "$REPO"
  run env -u BATS_TEST_TMPDIR -u BATS_FILE_TMPDIR -u BATS_RUN_TMPDIR "$bats" --tap --timing "$f"
  assert_failure
  theirs="$(verdicts "$output")"
  assert_equal "$(printf '%s\n' "$theirs" | sed -E 's/ [0-9]+ .*//' | tr '\n' ' ')" "$ENGINE_CASES"
  run bash test/lib/fastbats "$f"
  assert_failure
  assert_equal "$(verdicts "$output")" "$theirs"
}

@test "test/run: CI=true, --release and TEST_ENGINE=bats run a quick file with bats" {
  put a.bats '[ -n "${BATS_LIBEXEC:-}" ]'
  suite TEST_ENGINE= --
  assert_failure
  suite TEST_ENGINE= CI=true --
  assert_success
  suite TEST_ENGINE= -- quick --release
  assert_success
  suite TEST_ENGINE=bats --
  assert_success
  assert_equal "$(last_line)" "PASS 1 tests"
}
