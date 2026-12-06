#!/usr/bin/env bats
# Scenario a: an empty .claude folder.
# setup_file runs it once (test/helpers/install-run.bash); it needs an installed Claude Code (no login is used).

load ../helpers/common
load ../helpers/install-bats

setup_file() { install_setup_file a; }
teardown_file() { install_teardown_file; }

# bats test_tags=feature:install
@test "fresh install: claude doctor exits 0" {
  passed "a: claude doctor exits 0"
}

# bats test_tags=feature:install
@test "fresh install: claude-config.json names this clone" {
  passed "a: claude-config.json names this clone"
}

# bats test_tags=feature:install,feature:install-check
@test "fresh install: no .pre-link file is left and --check shows every repo agent installed or kept" {
  passed "a: no .pre-link anywhere under the home"
  passed "a: --check shows every repo agent installed or kept"
}
