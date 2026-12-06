#!/usr/bin/env bats
# not on Windows: the stock PATH is a macOS/Linux case
# Scenario stock: /bin/bash with the stock PATH; python3 and tmux missing.
# setup_file runs it once (test/helpers/install-run.bash); it needs an installed Claude Code (no login is used).

load ../helpers/common
load ../helpers/install-bats

setup_file() { install_setup_file stock; }
teardown_file() { install_teardown_file; }

# bats test_tags=feature:install
@test "python3 and tmux missing: install.sh stops, names both with their install commands, changes nothing" {
  passed "stock: python3 and tmux absent"
  passed "stock: names python3 and its install command"
  passed "stock: names tmux and its install command"
  passed "stock: nothing was changed"
}

# bats test_tags=feature:install
@test "tmux missing with --terminal: install.sh stops, names it, changes nothing" {
  passed "stock: tmux absent with --terminal"
  passed "stock, tmux only: names tmux and its install command"
  passed "stock, tmux only: nothing was changed"
}

# bats test_tags=feature:install
@test "stock PATH: the install works and prints the claude mcp add command while claude is absent" {
  passed "stock: /bin/bash install with the stock PATH exits 0"
  passed "stock: claude absent"
}

# bats test_tags=feature:install
@test "stock PATH: a rerun with claude present works" {
  passed "stock: rerun once claude is on PATH"
}
