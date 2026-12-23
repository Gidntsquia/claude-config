#!/usr/bin/env bats
# Every hook in settings.json with the script it calls missing: none blocks, each says once that it is off.

load helpers/common

setup() {
  temp_home
  P="$BATS_TEST_TMPDIR/project"
  mkdir -p "$P/.git" "$TEST_HOME/bin"
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SUBAGENT_MODEL
}

# hooks: one line per hook in settings.json, `<event><TAB><command>`, read once for the file
hooks() { cat "$BATS_FILE_TMPDIR/hooks"; }
setup_file() {
  python3 -c '
import json, sys
for event, groups in json.load(open(sys.argv[1]))["hooks"].items():
    for g in groups:
        for h in g["hooks"]:
            print(event + "\t" + h["command"].replace("\n", " "))' "$REPO/settings.json" > "$BATS_FILE_TMPDIR/hooks"
}

# with_nothing_installed <event>: run that event's commands in a home that holds none of the scripts
with_nothing_installed() {
  local event cmd n=0
  while IFS="$(printf '\t')" read -r event cmd; do
    [ "$event" = "$1" ] || continue
    n=$((n + 1))
    printf '{"session_id":"gone-%s","tool_name":"Bash","tool_input":{"command":"ls"}}' "$n" |
      env HOME="$TEST_HOME" TMPDIR="$BATS_TEST_TMPDIR" /bin/sh -c "$cmd" >> "$BATS_TEST_TMPDIR/said" || return 1
  done << EOF
$(hooks)
EOF
  [ "$n" -gt 0 ]
}

# bats test_tags=feature:usage-guard
@test "hooks: settings.json hooks only the events the tests below cover" {
  # the format hook's PostToolUse entry goes into a script the user runs (plans/finish.sh): one more once it is there
  local post=1
  ! hooks | grep -q 'format-on-edit/format.sh' || post=2
  assert_equal "$(hooks | cut -f1 | sort | uniq -c | awk '{print $2 "=" $1}' | tr '\n' ' ')" \
    "PostToolUse=$post PreToolUse=3 SessionStart=1 SubagentStart=1 SubagentStop=1 UserPromptExpansion=1 "
}

# bats test_tags=feature:usage-guard
@test "hooks: UserPromptExpansion with the run-agent script missing exits 0 and says nothing" {
  with_nothing_installed UserPromptExpansion
  assert_equal "$(cat "$BATS_TEST_TMPDIR/said")" ""
}

# bats test_tags=feature:usage-guard
@test "hooks: PreToolUse with the guard missing blocks nothing and says once per session that it is off" {
  with_nothing_installed PreToolUse
  with_nothing_installed PreToolUse
  assert_equal "$(grep -o 'guard is off' "$BATS_TEST_TMPDIR/said" | wc -l | tr -d ' ')" 3
}

# bats test_tags=feature:usage-guard
@test "hooks: PostToolUse, SessionStart, SubagentStart and SubagentStop with the guard missing each exit 0 and say it is off" {
  # the notice is given once per session and temp folder, so each event gets a temp folder of its own
  local event top="$BATS_TEST_TMPDIR"
  for event in PostToolUse SessionStart SubagentStart SubagentStop; do
    BATS_TEST_TMPDIR="$top/$event"
    mkdir "$BATS_TEST_TMPDIR"
    with_nothing_installed "$event" || {
      echo "$event: a hook command failed"; return 1
    }
    grep -q 'guard is off' "$BATS_TEST_TMPDIR/said" || {
      echo "$event: did not say the guard is off"; return 1
    }
  done
  BATS_TEST_TMPDIR="$top"
  # the format hook (hooks/format-on-edit), a PostToolUse hook too: with no formatter it leaves the file alone, with
  # one it hands it a Python or shell file and never a file of the guard
  local bin="$top/bin" none="$top/none" f
  mkdir -p "$bin" "$none" "$top/hooks/usage-guard"
  for f in ruff shfmt; do
    printf '#!/bin/sh\necho "%s $*" >> "%s/formatted"\n' "$f" "$top" > "$bin/$f"
    chmod +x "$bin/$f"
  done
  for f in a.py b.sh hooks/usage-guard/c.py d.txt; do
    echo 'x  =  1' > "$top/$f"
    printf '{"tool_name":"Edit","tool_input":{"file_path":"%s"}}' "$top/$f" |
      PATH="$none" "$BASH" "$REPO/hooks/format-on-edit/format.sh"
    assert_equal "$(cat "$top/$f")" 'x  =  1'
    printf '{"tool_name":"Edit","tool_input":{"file_path":"%s"}}' "$top/$f" |
      PATH="$bin" "$BASH" "$REPO/hooks/format-on-edit/format.sh"
  done
  assert_equal "$(sed "s|$top/||" "$top/formatted")" "ruff format --quiet --force-exclude -- a.py
shfmt -w -i 2 -ci -sr -- b.sh"
}
