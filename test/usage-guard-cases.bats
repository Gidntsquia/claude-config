#!/usr/bin/env bats
# stays bats: CI only: the guard's own suite, as CI has run it
# Moved here from test/quick/usage-guard.bats: over 5 s there (docs/test-speed.md lists each test).
# The usage guard's own suite, its cases in one python process (test/fixtures/usage-guard/suite.sh). The file whole,
# with a process per hook call and its replay of real logs, is test/machine/usage-guard.bats.

load helpers/common

setup() {
  temp_home
  P="$BATS_TEST_TMPDIR/project"
  mkdir -p "$P/.git" "$TEST_HOME/bin"
  unset CLAUDECODE CLAUDE_CODE_ENTRYPOINT CLAUDE_CODE_SUBAGENT_MODEL
}

on_windows() {
  case "$(uname -s)" in MINGW* | MSYS* | CYGWIN*) return 0 ;; esac; return 1
}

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

# why: branch hooks/usage-guard/guard_cli.py:inside_claude
# bats test_tags=feature:usage-guard,slow
@test "usage-guard: the cases of the usage guard's own suite pass, now and at 11:50 PM ET" {
  ! on_windows || skip "hooks/usage-guard/test.sh needs a Linux or a Mac"
  # on a Mac with Apple's own tools only
  local tools="$PATH" bash=bash
  ! on_mac || { tools=/usr/bin:/bin:/usr/sbin:/sbin bash=/bin/bash; }
  # The account's own home, as in a terminal: under any other HOME five of its "refuses inside a Claude session"
  # cases fail. The suite makes its own scratch folders.
  run env -i PATH="$tools" HOME="$REAL_HOME" LANG=C.UTF-8 "$bash" "$REPO/test/fixtures/usage-guard/suite.sh" --cases
  assert_success
  assert_a_line_matches '^[0-9]+ passed, 0 failed$'

  # And at 11:50 PM ET. The suite once took "now" from the clock and added minutes: from 11:40 PM its resent
  # commands fell on the next day, whose count is another file (70 of 300 weekly runs failed on it).
  echo "case: at 11:50 PM ET"
  # The stand-in clock is a zone: a scratch zone folder in which America/New_York is a fixed offset that makes this
  # moment 11:50 PM. `date` (TZDIR), the guard's python (PYTHONTZPATH) and the status line (STATUSLINE_GUARD_TZ) read
  # it, and file times stay true. Apple's `date` does not know TZDIR, and takes the path of the zone's file.
  local z="$BATS_TEST_TMPDIR/zone" off sign="" zone=America/New_York
  # the offset from UTC that makes now 11:50 PM of today's ET date (the status line names the day by its own rule)
  off=$(python3 -c '
import calendar, sys, time
print(calendar.timegm(time.strptime(sys.argv[1] + " 23:50", "%Y-%m-%d %H:%M")) - int(time.time()))' "$(TZ=America/New_York date +%F)")
  [ "$off" -ge 0 ] || {
    off=$((-off))
    sign=-
  }
  mkdir -p "$z"
  printf 'Zone America/New_York %s%d:%02d:%02d - EST\n' "$sign" $((off / 3600)) $((off % 3600 / 60)) $((off % 60)) > "$z/src"
  PATH="$PATH:/usr/sbin" zic -d "$z" "$z/src"
  ! on_mac || zone=":$z/America/New_York"
  assert_equal "$(TZDIR="$z" TZ="$zone" date +%H:%M)" "23:50"
  assert_equal "$(PYTHONTZPATH="$z" python3 -c 'import datetime, zoneinfo; print(datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%H:%M"))')" "23:50"
  run env -i PATH="$tools" TZDIR="$z" PYTHONTZPATH="$z" STATUSLINE_GUARD_TZ="$zone" HOME="$REAL_HOME" LANG=C.UTF-8 "$bash" "$REPO/test/fixtures/usage-guard/suite.sh" --cases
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
  done << EOF
$(hooks)
EOF
  [ "$n" -gt 0 ]
}
