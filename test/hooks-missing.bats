#!/usr/bin/env bats
# Every hook in settings.json with the script it calls missing: none blocks, each says once that it is off.

load helpers/common

setup() {
  temp_home
  P="$BATS_TEST_TMPDIR/project"
  mkdir -p "$P/.git" "$TEST_HOME/bin"
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SUBAGENT_MODEL
}

# $BATS_FILE_TMPDIR/hooks: one line per hook in settings.json, `<event><TAB><command>`, read once for the file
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
  local event cmd n=0 tab=$'\t'
  while IFS="$tab" read -r event cmd; do
    [ "$event" = "$1" ] || continue
    n=$((n + 1))
    HOME="$TEST_HOME" TMPDIR="$BATS_TEST_TMPDIR" /bin/sh -c "$cmd" >> "$BATS_TEST_TMPDIR/said" \
      <<< "{\"session_id\":\"gone-$n\",\"tool_name\":\"Bash\",\"tool_input\":{\"command\":\"ls\"}}" || return 1
  done < "$BATS_FILE_TMPDIR/hooks"
  [ "$n" -gt 0 ]
}

# bats test_tags=feature:usage-guard
@test "hooks: settings.json hooks only the events the tests below cover" {
  # the format hook's PostToolUse entry is the user's to paste (plans/settings-lines.md): one more once it is there
  local post=1
  [[ $(< "$BATS_FILE_TMPDIR/hooks") != *format-on-edit/format.sh* ]] || post=2
  assert_equal "$(exec python3 -c '
import collections, sys
events = collections.Counter(line.split("\t")[0] for line in open(sys.argv[1], encoding="utf-8"))
print(*(f"{event}={events[event]}" for event in sorted(events)))' "$BATS_FILE_TMPDIR/hooks")" \
    "PostToolUse=$post PreToolUse=3 SessionStart=1 SubagentStart=1 SubagentStop=1 UserPromptExpansion=1"
}

# bats test_tags=feature:usage-guard
@test "hooks: UserPromptExpansion with the run-agent script missing exits 0 and says nothing" {
  with_nothing_installed UserPromptExpansion
  [ ! -s "$BATS_TEST_TMPDIR/said" ]
}

# bats test_tags=feature:usage-guard
@test "hooks: PreToolUse with the guard missing blocks nothing and says once per session that it is off" {
  with_nothing_installed PreToolUse
  with_nothing_installed PreToolUse
  local line n=0
  while IFS= read -r line; do
    [[ $line != *'guard is off'* ]] || n=$((n + 1))
  done < "$BATS_TEST_TMPDIR/said"
  assert_equal "$n" 3
}

# bats test_tags=feature:usage-guard
@test "hooks: PostToolUse, SessionStart, SubagentStart and SubagentStop with the guard missing each exit 0 and say it is off" {
  # the notice is given once per session and temp folder, so each event gets a temp folder of its own
  local event top="$BATS_TEST_TMPDIR"
  mkdir "$top"/{PostToolUse,SessionStart,SubagentStart,SubagentStop}
  for event in PostToolUse SessionStart SubagentStart SubagentStop; do
    BATS_TEST_TMPDIR="$top/$event"
    with_nothing_installed "$event" || {
      echo "$event: a hook command failed"; return 1
    }
    [[ $(< "$BATS_TEST_TMPDIR/said") == *'guard is off'* ]] || {
      echo "$event: did not say the guard is off"; return 1
    }
  done
  BATS_TEST_TMPDIR="$top"
  # the format hook (hooks/format-on-edit), a PostToolUse hook too: with no formatter it leaves the file alone, with
  # one it hands it a Python or shell file and never a file of the guard
  local bin="$FIX/stand-ins/noted" none="$top/none" f
  export NOTED_CALLS="$top/formatted"
  mkdir -p "$none" "$top/hooks/usage-guard"
  for f in a.py b.sh hooks/usage-guard/c.py d.txt; do
    echo 'x  =  1' > "$top/$f"
    PATH="$none" "$BASH" "$REPO/hooks/format-on-edit/format.sh" <<< "{\"tool_name\":\"Edit\",\"tool_input\":{\"file_path\":\"$top/$f\"}}"
    assert_equal "$(< "$top/$f")" 'x  =  1'
    PATH="$bin" "$BASH" "$REPO/hooks/format-on-edit/format.sh" <<< "{\"tool_name\":\"Edit\",\"tool_input\":{\"file_path\":\"$top/$f\"}}"
  done
  local formatted
  formatted="$(< "$top/formatted")"
  assert_equal "${formatted//$top\//}" "ruff format --quiet --force-exclude -- a.py
shfmt -w -i 2 -ci -sr -- b.sh"
}
