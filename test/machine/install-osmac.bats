#!/usr/bin/env bats
# not on Windows: a pretend WSL or Mac install cannot pass --check on a real Windows host
# Scenario osmac: CLAUDE_CONFIG_INSTALL_OS=macos, then the same home as plain Linux.
# setup_file runs it once (test/helpers/install-run.bash); it needs an installed Claude Code (no login is used).

load ../helpers/common
load ../helpers/install-bats

setup_file() { install_setup_file osmac; }
teardown_file() { install_teardown_file; }

# bats test_tags=feature:install
@test "rerun as plain Linux: only the common tools remain" {
  passed "osmac: a rerun as plain Linux"
}

# bats test_tags=feature:install
@test "install as a Mac: the clone is unchanged" {
  passed "osmac: the clone is unchanged"
}
