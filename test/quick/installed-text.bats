#!/usr/bin/env bats
# core
# What installs into ~/.claude carries nothing of the author's own machine or projects.
# From test/owner-text.sh (its pin on the wording of CLAUDE.md line 8 is dropped: it tested prose, not behaviour)
# and the personal-path step of the old CI job.

load ../helpers/common

# bats test_tags=feature:installed-text
@test "no installed file names the author's projects or says to push the config repo" {
  cd "$REPO"
  # git's own grep reads the same files (--no-index: ignored ones too) on all cores: 11 ms for 50
  run git grep --no-index -n -e 'push changes there' -e 'descent-of-essence' -e 'Wordbound' -- CLAUDE.md settings.json agents skills hooks bin
  assert_output ""
  assert_failure 1
}

# bats test_tags=feature:installed-text
@test "settings.json is valid JSON" {
  run python3 -I -S -c 'import json, sys; json.load(open(sys.argv[1], encoding="utf-8"))' "$REPO/settings.json"
  assert_success
}

# bats test_tags=feature:installed-text
@test "no tracked installed file holds a personal home path" {
  run bash "$REPO/bin/find-personal-paths.sh" "$REPO"
  refute_a_line_matches '^[^W]'
  assert_success
}

# bats test_tags=feature:installed-text
@test "a tracked file holding a personal home path fails the check and is named" {
  temp_home
  clone="$BATS_TEST_TMPDIR/clone"
  git init -q "$clone"
  printf 'see %s\n' "/Us""ers/somebody/notes" > "$clone/notes.md"
  git -C "$clone" add notes.md
  run bash "$REPO/bin/find-personal-paths.sh" "$clone"
  assert_failure 1
  assert_output --partial "notes.md"
  refute_output --partial "WARN"
}
