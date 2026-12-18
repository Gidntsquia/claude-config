#!/usr/bin/env bats
# core
# mods/defer-artifact: its hooks module, loaded through hooks.json by a stand-in host under node.

load ../helpers/common

MOD="$REPO/mods/defer-artifact"

setup() { temp_home; }

PLAIN='[{"tool":"Artifact","description":"Publish a page"}]'
OTHERS='[{"tool":"Bash","description":"Run a command"},{"tool":"Read","description":"Read a file"}]'
NONE='[]'
FAILS='[{"tool":"Artifact","description":"Publish a page","failFirst":true}]'

# One node start for the file: the host answers the four lists, a line each, each with the mod loaded afresh.
setup_file() {
  command -v node >/dev/null 2>&1 || return 0
  local rc=0
  node "$REPO/test/fixtures/defer-artifact/host.mjs" "$MOD" "$PLAIN" "$OTHERS" "$NONE" "$FAILS" >"$BATS_FILE_TMPDIR/answers" 2>&1 || rc=$?
  echo "$rc" >"$BATS_FILE_TMPDIR/rc"
}

# describe <n>: the host's exit status and its answer to the n-th list
describe() {
  command -v node >/dev/null 2>&1 || skip "node missing"
  run awk -v n="$1" -v rc="$(<"$BATS_FILE_TMPDIR/rc")" 'rc != 0 || NR == n; END { exit rc }' "$BATS_FILE_TMPDIR/answers"
}

# bats test_tags=feature:defer-artifact
@test "the Artifact tool is described as deferred and keeps the rest of its description" {
  describe 1   # $PLAIN
  assert_success
  assert_output --partial '"results":[{"description":"Publish a page","inputSchema":{"type":"object"},"isDeferred":true}]'
}

# bats test_tags=feature:defer-artifact
@test "other tools are left as they were" {
  describe 2   # $OTHERS
  assert_success
  assert_output --partial '"results":[{"description":"Run a command","inputSchema":{"type":"object"}},{"description":"Read a file","inputSchema":{"type":"object"}}]'
}

# bats test_tags=feature:defer-artifact
@test "the mod hooks only the description of the Artifact tool" {
  describe 3   # $NONE
  assert_success
  assert_output '{"registered":[["tool.describe",{"tool":"Artifact"}]],"results":[]}'
}

# bats test_tags=feature:defer-artifact
@test "if describing Artifact fails once, the mod falls back to the normal description" {
  describe 4   # $FAILS
  assert_success
  assert_output --partial '"results":[{"description":"Publish a page","inputSchema":{"type":"object"}}]'
}

# bats test_tags=feature:defer-artifact
@test "the mod has the manifest the installer looks for" {
  run python3 -c 'import json,sys; sys.stdout.reconfigure(newline="\n"); m=json.load(open(sys.argv[1], encoding="utf-8")); sys.stdout.write(m["name"] + "\n" + m["version"])' "$MOD/.claude-plugin/plugin.json"
  assert_success
  assert_output --regexp '^defer-artifact
[0-9]+\.[0-9]+\.[0-9]+$'
}
