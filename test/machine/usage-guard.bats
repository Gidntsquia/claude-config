#!/usr/bin/env bats
# The usage guard's own suite, whole and as it is: a real process per hook call, and at its end the replay of this
# machine's real session logs. The quick tier runs the same cases in one python process (test/quick/usage-guard.bats).

load ../helpers/common

setup() { temp_home; }

# bats test_tags=feature:usage-guard
@test "usage-guard: its own suite passes" {
  [ "$(uname -s)" = Linux ] || skip "hooks/usage-guard/test.sh needs bash 4 and GNU date: it runs on Linux"
  # The account's own home, as in a terminal: under any other HOME five of its "refuses inside a Claude session"
  # cases fail. The suite makes its own scratch folders.
  run env -i PATH="$PATH" HOME="$REAL_HOME" LANG=C.UTF-8 bash "$REPO/hooks/usage-guard/test.sh"
  assert_success
  assert_a_line_matches '^[0-9]+ passed, 0 failed$'
}
