#!/usr/bin/env bats
# Moved here from test/quick/usage-guard.bats: over 5 s there (docs/test-speed.md lists each test).
# The usage guard's own suite, its cases in one python process (test/fixtures/usage-guard/suite.sh). The file whole,
# with a process per hook call and its replay of real logs, is test/machine/usage-guard.bats.

load ../helpers/common

setup() {
  temp_home
  P="$BATS_TEST_TMPDIR/project"
  mkdir -p "$P/.git" "$TEST_HOME/bin"
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SUBAGENT_MODEL
}

on_windows() { case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) return 0 ;; esac; return 1; }

# ask <agent type or -> <shell command>: one PreToolUse Bash hook call
ask() {
  python3 -c '
import json, sys
agent, cwd, cmd = sys.argv[1:]
d = {"hook_event_name": "PreToolUse", "session_id": "s1", "cwd": cwd, "tool_name": "Bash",
     "tool_input": {"command": cmd}, "tool_use_id": "toolu_1"}
if agent != "-":
    d["agent_type"] = agent
print(json.dumps(d))' "$1" "$P" "$2" > "$BATS_TEST_TMPDIR/hook.json"
  run bash -c 'python3 "$1" < "$2"' _ "$REPO/hooks/usage-guard/usage_guard.py" "$BATS_TEST_TMPDIR/hook.json"
}

# bats test_tags=feature:usage-guard
@test "usage-guard: the cases of its own suite pass" {
  [ "$(uname -s)" = Linux ] || skip "hooks/usage-guard/test.sh needs bash 4 and GNU date: it runs on Linux"
  # The account's own home, as in a terminal: under any other HOME five of its "refuses inside a Claude session"
  # cases fail. The suite makes its own scratch folders.
  run env -i PATH="$PATH" HOME="$REAL_HOME" LANG=C.UTF-8 bash "$REPO/test/fixtures/usage-guard/suite.sh" --cases
  assert_success
  assert_a_line_matches '^[0-9]+ passed, 0 failed$'
}

# hooks: one line per hook in settings.json, `<event><TAB><command>`
hooks() {
  python3 -c '
import json, sys
for event, groups in json.load(open(sys.argv[1]))["hooks"].items():
    for g in groups:
        for h in g["hooks"]:
            print(event + "\t" + h["command"].replace("\n", " "))' "$REPO/settings.json"
}

# with_nothing_installed <event>: run that event's commands in a home that holds none of the scripts
with_nothing_installed() {
  local event cmd n=0
  while IFS="$(printf '\t')" read -r event cmd; do
    [ "$event" = "$1" ] || continue
    n=$((n + 1))
    printf '{"session_id":"gone-%s","tool_name":"Bash","tool_input":{"command":"ls"}}' "$n" |
      env HOME="$TEST_HOME" TMPDIR="$BATS_TEST_TMPDIR" /bin/sh -c "$cmd" >> "$BATS_TEST_TMPDIR/said" || return 1
  done <<EOF
$(hooks)
EOF
  [ "$n" -gt 0 ]
}
