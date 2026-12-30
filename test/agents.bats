#!/usr/bin/env bats
# The agent files and what they name, the two MCP servers, the settings merge, and the usage API.
load helpers/common

setup_file() { slow_story servers; }
setup() {
  temp_home
  W="$BATS_TEST_TMPDIR"
}
# listed <server>: what it answered to tools/list
listed() {
  command -v uv > /dev/null 2>&1 || skip "uv missing"
  saw "$1"
  assert_success
}

# why: branch agents/*.md:the files, scripts, options, tools and agents they send a session to
@test "smoke agent-prompts: every file, script, run-agent option, MCP tool and agent an agent names exists, and the wait hook counts and refuses" {
  run python3 "$FIX/agent-prompts/names.py" "$REPO"
  assert_success
  a_line '^ok [0-9]+ names$'
  # the hooks the worker and the researcher files name answer their made-up calls: one python for all of them, and
  # each case's `# why:` line is in the file
  run python3 "$FIX/agent-hooks/cases.py" "$REPO/agents/worker/wait.py" "$REPO/agents" "$W"
  assert_output "ok 44 calls"
}

# why: branch scripts/find-personal-paths.sh:scan
@test "smoke installed-text: no installed file names the author's projects or home, and one that does is named" {
  cd "$REPO"
  run git grep --no-index -n -e 'push changes there' -e 'descent-of-essence' -e 'Wordbound' -- CLAUDE.md settings.json agents skills hooks bin scripts
  assert_failure 1
  assert_output ""
  run git grep --no-index -n -e workout-visualizer -e pogo-gbl -- 'agents/*.md' hooks scripts local-tools wsl ':!agents/*/*'
  assert_failure 1
  assert_output ""
  run bash "$REPO/scripts/find-personal-paths.sh" "$REPO"
  assert_success
  no_line '^[^W]' # a WARN line names an untracked file of yours
  git init -q "$W/clone"
  printf 'see %s\n' "/Us""ers/somebody/notes" > "$W/clone/notes.md"
  git -C "$W/clone" add notes.md
  run bash "$REPO/scripts/find-personal-paths.sh" "$W/clone"
  assert_failure 1
  assert_output "notes.md"
}

# why: branch scripts/merge-settings.py:main
@test "smoke context-trims: a new user gets every trim, and a user's own choices win over the repo's" {
  local fx="$FIX/context-trims" out="$W/out.json"
  merge() { python3 "$REPO/scripts/merge-settings.py" "$fx/repo.json" "$1" "$out"; }
  run merge "$W/absent.json"
  assert_output --partial "settings merge: kept 0 of your keys, added 7"
  cp "$out" "$W/new-user.json"
  run merge "$fx/user.json"
  assert_success
  run python3 -c 'import json,sys
new, repo, out = (json.load(open(p, encoding="utf-8")) for p in sys.argv[1:])
print(new == repo, json.dumps(out["permissions"]["deny"]))' "$W/new-user.json" "$fx/repo.json" "$out"
  assert_output --partial 'True ["Bash(rm:*)", "Workflow", "ReportFindings", "Agent(statusline-setup)"]'
}

# ---- the usage API: the real `security`, TLS stack and API, with a made-up login in a throwaway home ----------------
usage_setup() {
  P="$REPO/skills/run-agent/scripts"
  unset RUN_AGENT_USAGE_FILE RUN_AGENT_NOW RUN_AGENT_NO_RETRY
  if on_mac; then
    # one keychain for the file, in a home the tests that read it share: making it is six starts of `security`
    temp_home "$BATS_FILE_TMPDIR/keychain-home"
    once "$TEST_HOME/keychain" make_keychain
    read -r FAKE < "$TEST_HOME/token"
  else
    FAKE="sk-ant-oat01-not-a-real-token-$$-$(exec date +%s)"
    printf '{"claudeAiOauth":{"accessToken":"%s","expiresAt":4102444800000}}\n' "$FAKE" > "$TEST_HOME/credentials.json"
  fi
  export FAKE RUN_AGENT_HOME="$BATS_TEST_TMPDIR/run-agent" RUN_AGENT_CRED_FILE="$TEST_HOME/credentials.json"
}
# A keychain of the tests' own, inside that home, holding the made-up login.
make_keychain() {
  local kc="$TEST_HOME/Library/Keychains/login.keychain-db" pw="scratch-$$"
  FAKE="sk-ant-oat01-not-a-real-token-$$-$(exec date +%s)"
  mkdir -p "$TEST_HOME/Library/Keychains"
  security create-keychain -p "$pw" "$kc"
  security unlock-keychain -p "$pw" "$kc" > /dev/null 2>&1 || true # a hosted runner may lock it
  security set-keychain-settings "$kc"
  security list-keychains -d user -s "$kc"
  security default-keychain -d user -s "$kc"
  security add-generic-password -s "Claude Code-credentials" -a "test" -A \
    -w "{\"claudeAiOauth\":{\"accessToken\":\"$FAKE\",\"expiresAt\":4102444800000}}" "$kc" || return 1
  echo "$FAKE" > "$TEST_HOME/token"
}

# why: bug 5 (escape:5) a Keychain Not Found dialog came from a throwaway home; the login is read from a keychain of its own
@test "macOS: parse.py reads the login token from the Keychain through the real security" {
  on_mac || skip "only a Mac has a Keychain"
  kc() {
    HOME="$REAL_HOME" security list-keychains -d user 2>&1
    HOME="$REAL_HOME" security default-keychain 2>&1
  }
  local before
  before="$(kc)"
  usage_setup
  run python3 -c '
import os, sys
sys.path.insert(0, sys.argv[1])
import usage_window
t = usage_window.oauth_token()
print("match" if t == os.environ["FAKE"] else "no token" if not t else "another token")' "$P"
  assert_output match
  # the assistant's server too, with an old credentials file beside the Keychain
  mkdir -p "$HOME/.claude/skills"
  ln -s "$REPO/skills/run-agent" "$HOME/.claude/skills/run-agent"
  echo '{"claudeAiOauth":{"accessToken":"an-old-token"}}' > "$HOME/.claude/.credentials.json"
  run python3 -c '
import io, os, sys, urllib.request
sys.path.insert(0, sys.argv[1])
import usage_resets
def look(request, **kw):
    print("match" if request.get_header("Authorization") == "Bearer " + os.environ["FAKE"] else "another token")
    return io.BytesIO(b"{}")
urllib.request.urlopen = look
usage_resets.usage_resets()' "$REPO/assistant/mcp"
  assert_output match
  assert_equal "$(kc)" "$before"
}

# why: bug 2 (escape:2) the usage API call always failed on macOS: no CA bundle, and the login is only in the Keychain
@test "the real usage API answers a made-up token with HTTP 401 over verified TLS" {
  usage_setup
  run python3 -c '
import sys
sys.path.insert(0, sys.argv[1])
import usage_window
epoch, why = usage_window.fetch_reset()
print("epoch %s" % epoch if epoch else why)' "$P"
  output="${output//$FAKE/<token>}"
  refute_output --partial CERTIFICATE
  a_line '^HTTPError: HTTP Error 401'
}

# why: branch skills/run-agent/scripts/usage_window.py:usage_reply
@test "the usage request trusts the system's certificates when Python itself finds none" {
  [ -f /etc/ssl/cert.pem ] || skip "this system has no /etc/ssl/cert.pem to fall back on"
  usage_setup
  mkdir "$W/no-certs"
  : > "$W/no-certs.pem"
  SSL_CERT_FILE="$W/no-certs.pem" SSL_CERT_DIR="$W/no-certs" run python3 -c '
import io, sys, urllib.request
sys.path.insert(0, sys.argv[1])
import usage_window
def look(req, timeout=None, context=None, **kw):
    print("certificates trusted" if context and context.get_ca_certs() else "no certificates trusted")
    return io.BytesIO(b"{}")
urllib.request.urlopen = look
usage_window.fetch_reset()' "$P"
  assert_output "certificates trusted"
}

# why: branch skills/run-agent/scripts/usage_window.py:window_reset
@test "smoke usage-api: the window reset shown is the five-hour window's, not the weekly one" {
  export RUN_AGENT_USAGE_FILE="$TEST_HOME/usage.json" RUN_AGENT_HOME="$TEST_HOME/run-agent" RUN_AGENT_NOW=1792706400
  printf '%s\n' '{"five_hour":{"utilization":40,"resets_at":"2026-10-23T00:20:00.251269+00:00"},"seven_day":{"utilization":10,"resets_at":"2026-10-27T12:00:00.000000+00:00"}}' > "$RUN_AGENT_USAGE_FILE"
  step reset python3 "$REPO/skills/run-agent/scripts/parse.py" --window-reset & # read at the end: the login check goes on beside it

  # the login check of the same account names one cause and its fix in its last line
  if on_windows; then # it runs on WSL and macOS
    window_reset_shown
    return
  fi
  local lock="$HOME/.claude/.oauth_refresh.lock"
  login_stand_ins
  login_check
  a_line '^no cause found: run again at the next prompt, before logging in$'
  a_line '^Sign-in ends: *2099-01-19 09:56 PM ET$'
  # five more in one python (test/fixtures/calls.py): a lock left behind, --fix while a claude runs and without one, a
  # clock 90 s off, a login that is over
  local t=$'\t'
  PATH="$FIX/stand-ins/login:$PATH" python3 "$FIX/calls.py" "$REPO/scripts/login_check.py" "$BATS_FILE_TMPDIR" << STEPS
\$${t}mkdir "$lock"; : > "$lock/left"
locked${t}
>>${t}$W/ps${t}   77 pts/3    claude --agent worker a-private-prompt
running${t}--fix
\$${t}[ -f "$lock/left" ] && echo "    1 ??       /sbin/init" > "$W/ps"
fixed${t}--fix
\$${t}[ ! -e "$lock" ] && [ -f "$lock".20*/left ] && echo 90 > "$W/off"
clock${t}
>${t}$W/off${t}0
>${t}$W/status${t}Sign-in ends: 2020-01-20T02:56:00.000Z
over${t}
STEPS
  saw locked
  a_line '^leftover lock: update, then run with --fix$'
  saw running
  assert_failure
  a_line '^  pid 77 on pts/3 \(agent worker\)$'
  refute_output --partial a-private-prompt
  saw fixed
  assert_success
  saw clock
  a_line '^wrong clock: '
  saw over
  a_line '^login ended on 2020-01-19 09:56 PM ET: log in once, lasts about 28 days$'
  output="$(< "$HOME/.claude/login-check.log")"
  assert_equal "$(exec grep -c ' ET | ' <<< "$output")" 6
  no_line 'sk-ant|made-up|private'
  window_reset_shown
}
window_reset_shown() {
  wait
  saw reset
  assert_success
  assert_output --partial "$(printf '1792714801\tlive')" # rounded up to a whole second
}

# login_check: scripts/login-check.sh in the throwaway home with stand-ins for all it asks
login_check() { PATH="$FIX/stand-ins/login:$PATH" run bash "$REPO/scripts/login-check.sh"; }

# login_stand_ins: what the stand-ins of test/fixtures/stand-ins/login answer from: a claude (version and sign-in
# end), a ps, a clock $W/off seconds away; their security is an empty Keychain
login_stand_ins() {
  mkdir -p "$HOME/.claude"
  export LOGIN_ANSWERS="$W"
  echo "2.1.353 (Claude Code)" > "$W/version"
  echo "Sign-in ends: 2099-01-20T02:56:00.000Z" > "$W/status"
  echo "    1 ??       /sbin/init" > "$W/ps"
  echo 0 > "$W/off"
  echo '{"claudeAiOauth":{"accessToken":"sk-ant-oat01-made-up"}}' > "$HOME/.claude/.credentials.json"
}

# finder_checks: the planner's pick lists a small catalog whole and asks no model; a large one takes one call, which may
# name no file (planner-mcp/catalog.py:pick_text); a file a later one replaced is not listed and a corrected one says so
# in its note (planner-mcp/catalog.py:marks)
finder_checks() {
  local r="$TEST_HOME/files/app/plans/research" i
  mkdir -p "$r" "$TEST_HOME/.claude"
  printf '{"projects": "%s"}\n' "$TEST_HOME/files" > "$TEST_HOME/.claude/claude-config.json"
  printf '# Login\n\nAnswers: how long a login lasts\nCorrected by: login-2.md, it lasts 30 days\nResearched 2026-12-20 9:00 PM ET at commit abc1234\n' > "$r/login.md"
  printf '# Login, first try\nAnswers: how long a login lasts\nReplaced by: login.md\n' > "$r/gone.md"
  printf '# Old tests\n\n| a | table |\n\nThe suite is slow. It has 700 tests.\n' > "$r/old.md"
  printf '# Index\n' > "$r/README.md"
  export CLAUDE_CALLS="$W/calls"
  PATH="$FIX/stand-ins/none:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "the login"
  assert_success
  a_line "files/app/plans/research/login\.md$(printf '\t')how long a login lasts Corrected by: login-2\.md, it lasts 30 days$(printf '\t')2026-12-20$(printf '\t')abc1234"
  a_line "old\.md$(printf '\t')Old tests: The suite is slow\.$(printf '\t')20"
  a_line '^\(2 of 2 files, model calls: 0,'
  refute_output --partial "gone.md"
  assert_file_not_exist "$W/calls"
  for i in $(seq 98); do echo "# File $i" > "$r/f$i.md"; done
  PATH="$FIX/stand-ins/none:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "the login"
  assert_success
  assert_output --partial "(0 of 100 files, model calls: 1,"
  assert_equal "$(grep -c call "$W/calls")" 1
}

# why: branch helper-mcp/server.py:mcp.tool
# bats test_tags=slow
@test "smoke mcp-servers: the wiki server and the assistant list their tools, stamp-wiki writes a stamp it reads as in step, and the assistant's hook blocks typing into a pane" {
  local c="$W/clone"
  mkdir -p "$c/helper-mcp" "$c/wiki" "$c/agents"
  cp "$REPO/helper-mcp/server.py" "$REPO/helper-mcp/stamp-wiki" "$c/helper-mcp/"
  echo "I am the worker" | tee "$c/agents/planner.md" "$c/agents/worker.md" > "$c/agents/evaluator.md"
  echo "usage" > "$c/agents/USAGE.txt"
  printf '# Workflow\nThe planner writes the plan.\n' > "$c/wiki/Workflow.md"
  listed helper
  a_line "^agent_read wiki_list wiki_read wiki_search workflow_status$"
  run bash "$c/helper-mcp/stamp-wiki"
  assert_success
  PYTHONPATH="$FIX/mcp-stub" run python3 -c '
import importlib.util, sys
spec = importlib.util.spec_from_file_location("helper_server", sys.argv[1])
s = importlib.util.module_from_spec(spec); spec.loader.exec_module(s)
print(s.status()["stale"], s.status()["differing"])' "$c/helper-mcp/server.py"
  assert_output --partial "False []"
  # the wiki's quotes: a line that is in the agent file passes, and the real wiki is checked where it is cloned
  cp "$REPO/helper-mcp/check-wiki-quotes" "$c/helper-mcp/"
  printf '## The worker (`agents/worker.md`)\n> I am the worker\n' >> "$c/wiki/Workflow.md"
  run python3 "$c/helper-mcp/check-wiki-quotes"
  assert_success
  assert_output --partial "1/1 quoted lines found verbatim"
  printf '> a line the worker file lacks\n' >> "$c/wiki/Workflow.md"
  run python3 "$c/helper-mcp/check-wiki-quotes"
  assert_failure
  assert_output --partial "MISSING [worker] a line the worker file lacks"
  if [ -f "$REPO/wiki/Workflow.md" ]; then
    run python3 "$REPO/helper-mcp/check-wiki-quotes"
    assert_success
  fi
  finder_checks
  # why: branch assistant/hooks/guard.py:main
  listed assistant
  a_line "^assistant_jobs assistant_launch assistant_layout assistant_panes assistant_projects assistant_schedule assistant_send$"
  local hook="$REPO/assistant/hooks/guard.py"
  run python3 "$hook" <<< '{"tool_name":"Bash","tool_input":{"command":"tmux send-keys -t %1 hello Enter"}}'
  assert_failure 2
  assert_output --partial "assistant_send"
  run python3 "$hook" <<< '{"tool_name":"Bash","tool_input":{"command":"tmux list-panes -a"}}'
  assert_success
  assert_output ""
}
