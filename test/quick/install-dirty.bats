#!/usr/bin/env bats
# not on Windows: the older installers were never run on Windows without WSL
# Scenario dirty: an install of an older release (v1.2.1, v1.3.0-beta.5) with the user's own commits and edits,
# updated as UPDATING.md says. setup_file runs both once, side by side (test/helpers/install-run.bash); every test
# reads each run's checks. It needs an installed Claude Code (no login is used).

load ../helpers/common
load ../helpers/install-bats

FROM="v121:v1.2.1 beta5:v1.3.0-beta.5"

setup_file() {
  local c
  for c in $FROM; do
    mkdir -p "$BATS_FILE_TMPDIR/${c%%:*}"
    ( BATS_FILE_TMPDIR="$BATS_FILE_TMPDIR/${c%%:*}" install_setup_file "dirty-${c%%:*}" ) &
  done
  wait
}
teardown_file() {
  local c
  for c in $FROM; do SCN_OUT="$BATS_FILE_TMPDIR/${c%%:*}/scn" install_teardown_file; done
}

# each_release <function>: run it for each starting release, with V its version and SCN_OUT that run's results
each_release() {
  local c
  for c in $FROM; do
    V="${c#*:}"; SCN_OUT="$BATS_FILE_TMPDIR/${c%%:*}/scn"
    echo "case: $V"
    "$1"
  done
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: the starting install is as described" {
  checks() {
    passed "dirty: the install.sh of $V exits 0"
    passed "dirty: the clone is clean after that install"
    passed "dirty: his settings file is his own copy"
    passed "dirty: main has two commits the release lacks"
    passed "dirty: .claude/skills/review-skill is a link before"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: the merge, the settings conflict and install.sh keeping your skill happen" {
  checks() {
    passed "update: the current install.sh, no flags, exits 0"
    passed "dirty from $V: step 6 was a merge"
    passed "dirty from $V: the stash pop did stop"
    passed "dirty from $V: install.sh said it kept his skill"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: your commits, your files in them and your branch are still there" {
  checks() {
    passed "dirty: the clone holds the release"
    passed "dirty: his two commits are still in main's history"
    passed "dirty: 'my backup script' and"
    passed "dirty: his committed file"
    passed "dirty: his committed line is still in agents/planner.md"
    passed "dirty: .claude/agents/planner.md shows his committed line"
    passed "dirty: his branch my-experiments"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: session files, history and plugins are byte-identical" {
  checks() {
    passed "dirty: his session files, history.jsonl"
    passed "dirty: there were 5 such files"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates,feature:user-settings
@test "update from an older release with your edits: your settings file stays yours, with your keys and your edit" {
  checks() {
    passed "dirty: .claude's settings file is still his own copy"
    passed "dirty: his settings keys remain"
    passed "dirty: .claude's settings file holds his edit"
    passed "dirty: .claude's settings file parses as JSON"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: your uncommitted lines and notes file are back and the stash is empty" {
  checks() {
    passed "dirty: his line is still in CLAUDE.md"
    passed "dirty: his line is still in agents/helper.md"
    passed "dirty: his untracked notes file"
    passed "dirty: git stash list is empty"
    passed "dirty: .claude/CLAUDE.md shows his line too"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates,feature:user-settings
@test "update from an older release with your edits: the clone's settings file keeps your edit, takes the release's values, no conflict markers" {
  checks() {
    passed "dirty: his edit is still in the clone's settings file"
    passed "dirty: no conflict markers"
    passed "dirty: the settings file parses as JSON and holds"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "update from an older release with your edits: your own skill folder is untouched and everything else links into the clone" {
  checks() {
    passed "dirty: his real folder"
    passed "dirty: ... and is still a real folder"
    passed "dirty: every other skill is a link"
    passed "dirty: the agents resolve into the clone"
    passed "dirty: every link under .claude points into the clone"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates,feature:install-check
@test "update from an older release with your edits: --check passes, no new .pre-link copy, git status lists only your four files" {
  checks() {
    passed "dirty: --check exits 0"
    passed "dirty: the update made no .pre-link copy"
    passed "dirty: git status lists his four files"
  }
  each_release checks
}

# bats test_tags=feature:install,feature:updates
@test "dirty: each whole scenario ran to its end with no failed check" {
  checks() {
    ran_clean
  }
  each_release checks
}
