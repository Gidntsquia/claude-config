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

# field <file> <key>: the value of a one-line key in the frontmatter that opens the file
field() {
  awk -v k="$2" 'NR==1 { if ($0 != "---") exit; next } /^---$/ { exit }
    index($0, k ": ") == 1 { print substr($0, length(k) + 3) }' "$1"
}

# why: branch agents/*.md:the files, scripts, options, tools and agents they send a session to
@test "smoke agent-prompts: every file, script, run-agent option, MCP tool and agent an agent names exists, and the wait hook counts and refuses" {
  local a p s have tilde=$'\176' md=() n=0 bad=""
  for a in planner worker evaluator researcher plan-checker report-checker report-writer helper; do
    md+=("$REPO/agents/$a.md")
    [ "$(field "$REPO/agents/$a.md" name)" = "$a" ] && [ -n "$(field "$REPO/agents/$a.md" description)" ] || bad="$bad frontmatter:$a"
  done
  # claude-config.json is written by the installer; wiki/ is a separate clone
  for p in $(
    grep -ohE '\$(CFG|REPO)/[A-Za-z0-9_./-]+' "${md[@]}" | sed -E 's/^\$(CFG|REPO)\///; s/[.]+$//' | grep -vE '^(claude-config\.json$|wiki/)'
    grep -ohE '`(docs|skills|agents|local-tools|helper-mcp)/[A-Za-z0-9_./-]+\.(md|sh|py|mjs|json|jsonl)' "${md[@]}" | tr -d '`'
  ); do
    n=$((n + 1))
    [ -e "$REPO/$p" ] || bad="$bad $p"
  done
  for p in $(grep -ohE "$tilde/\.claude/skills/[A-Za-z0-9_./-]+\.(sh|py|mjs)" "${md[@]}" | sed 's/^.*\.claude\///' | sort -u); do
    n=$((n + 1))
    [ -x "$REPO/$p" ] || bad="$bad $p"
  done
  for s in $(grep -ohE '[A-Za-z0-9_-]+\.sh' "${md[@]}" | sort -u); do # every script ships for macOS and for WSL
    n=$((n + 1))
    p="$REPO/local-tools"
    [ -x "$REPO/skills/run-agent/scripts/$s" ] || [ -x "$REPO/skills/autopilot/scripts/$s" ] || [ -x "$p/common/$s" ] ||
      { [ -x "$p/macos/$s" ] && [ -x "$p/wsl/$s" ]; } || bad="$bad $s"
  done
  have=" $(sed -n '/^main() {$/,/^}$/p' "$REPO/skills/run-agent/scripts/run-agent.sh" | sed -nE 's/^ *(--[a-z| -]+)\).*/\1/p' | tr '|\n' '  ') "
  for p in $(grep -ohE 'run-agent\.sh --[a-z-]+' "${md[@]}" | awk '{ print $2 }' | sort -u); do
    n=$((n + 1))
    case "$have" in *" $p "*) ;; *) bad="$bad run-agent.sh:$p" ;; esac
  done
  have=" $(cd "$REPO" && sed -nE '/^ *@mcp\.tool/{s/.*name="([a-z_]+)".*/\1/p;n;s/^(async )?def ([a-z_]+).*/\2/p;}' \
    skills/run-agent/mcp/server.py planner-mcp/server.py helper-mcp/server.py | tr '\n' ' ') "
  for p in $(grep -ohE 'mcp__(run-agent|helper-wiki|research-catalog)__[a-z_]+' "${md[@]}" | sort -u); do
    n=$((n + 1))
    case "$have" in *" ${p##*__} "*) ;; *) bad="$bad $p" ;; esac
  done
  for a in $({
    grep -ohE -- '--agent [a-z][a-z-]+' "${md[@]}" | awk '{ print $2 }'
    sed -n 's/^tools:.*Agent(\([^)]*\)).*/\1/p' "${md[@]}" | tr -d ' ' | tr ',' '\n'
  } | sort -u); do
    n=$((n + 1))
    [ -f "$REPO/agents/$a.md" ] || bad="$bad agent:$a"
  done
  for p in $(grep -lE '(Agent tool starts|those Agent calls|with the Agent tool)' "${md[@]}"); do # one told to start agents has the tool for it
    n=$((n + 1))
    case ",$(field "$p" tools | tr -d ' ')," in *,Agent,* | *,Agent\(*) ;; *) bad="$bad no-Agent-tool:${p##*/}" ;; esac
  done
  assert_equal "$bad" ""
  # why: branch agents/researcher/lookups.py:main (the count hook researcher.md names counts a failed call, not a Write)
  p="$REPO/agents/$(grep -m1 -oE 'researcher/[a-z]+\.py' "$REPO/agents/researcher.md")"
  for a in PostToolUse:Bash PostToolUseFailure:Bash PostToolUse:Write PostToolUse:Read; do
    printf '{"hook_event_name":"%s","tool_name":"%s","session_id":"s","agent_id":"a"}' "${a%:*}" "${a#*:}" |
      RESEARCHER_LOOKUPS_DIR="$W/lookups" python3 "$p"
  done > "$W/counted"
  assert_equal "$(grep -o 'look-ups used [0-9]*' "$W/counted" | tr '\n' ',')" "look-ups used 1,look-ups used 2,look-ups used 3,"
  # why: branch agents/worker/wait.py:reminder (the worker's hook reminds after a long or sleeping foreground Bash call, and only then)
  grep -q 'worker/wait\.py' "$REPO/agents/worker.md" || fail "agents/worker.md names no wait hook"
  export WORKER_ALLOWANCE_DIR="$W/allowance"
  mkdir -p "$W/proj/plans"
  hook() { # hook <event> <rest of the JSON after tool_input's opening>: what wait.py prints for this made-up call
    printf '{"hook_event_name":"%s","tool_name":"Bash","session_id":"s","cwd":"%s","tool_input":%s}' "$1" "$W/proj" "$2" |
      python3 "$REPO/agents/worker/wait.py"
  }
  for a in 'long:{"command":"make test"},"duration_ms":95000' 'failed:{"command":"make test"},"duration_ms":95000' \
    'sleep:{"command":"sleep 30; cat log"},"duration_ms":30000' 'short:{"command":"ls"},"duration_ms":200' \
    'background:{"command":"sleep 300","run_in_background":true},"duration_ms":5' \
    'subagent:{"command":"sleep 300"},"duration_ms":300000,"agent_id":"a1"' 'broken:{'; do
    e=PostToolUse
    [ "${a%%:*}" = failed ] && e=PostToolUseFailure
    hook "$e" "${a#*:}" | grep -c "\"$e\", \"additionalContext\": \".*worker reminder: " || true
  done > "$W/reminded"
  assert_equal "$(tr '\n' ',' < "$W/reminded")" "1,1,1,0,0,0,0,"
  # why: branch agents/worker/wait.py:Round.count (the clock after a long command, in the foreground and behind)
  printf 'x\n[exited with code 0]\n' > "$W/behind.out"
  python3 -c 'import os, sys, time; os.utime(sys.argv[1], (time.time() + 150,) * 2)' "$W/behind.out"
  hook PostToolUse '{"command":"./sim.sh","run_in_background":true},"duration_ms":5,"tool_response":{"backgroundTaskId":"b1","backgroundOutputPath":"'"$W/behind.out"'"}' > "$W/clock"
  hook PostToolUse '{"command":"ls"},"duration_ms":200' >> "$W/clock"
  fhas "$W/clock" 'the background run `\./sim\.sh` took 1[45][0-9] s; this round.s long commands have used 3[34][0-9] s of the 3600 s check allowance, 32[56][0-9] s left'
  # why: branch agents/worker/wait.py:Round.refusal (a spent allowance refuses a command that was long before, with the clock's figures)
  hook PreToolUse '{"command":"make test"}' > "$W/allowed"
  [ ! -s "$W/allowed" ] || fail "refused under the allowance of 3,600 s: $(< "$W/allowed")"
  echo 'Check allowance: 5 min' > "$W/proj/plans/PLAN.md"
  used="$(grep -o 'have used [0-9]* s' "$W/clock")"
  run hook PreToolUse '{"command":"echo x > f; make test 2>&1 | tail"}'
  assert_output --partial '"permissionDecision": "deny"'
  assert_output --partial "nothing in this command ran"
  assert_output --partial "$used of the 300 s check allowance, 0 s left"
  # why: bug EVAL 2026-12-29 (a long script with new arguments started at a spent allowance; then the guard stopped quick work)
  echo 'Check allowance: 60 min' > "$W/proj/plans/PLAN.md"
  # one call of 100 s: a written file, an edit, a build and a slow run; then the slow run by itself
  a='cat > a.sh <<EOF\n#!/bin/bash\n./step.sh\nEOF\npython3 - <<EOF\nx = 1\nEOF\n./build.sh; N=9 ./play.sh one 90 out/one --before r1'
  hook PostToolUse '{"command":"'"$a"'"},"duration_ms":100000' > /dev/null
  hook PostToolUse '{"command":"N=9 ./play.sh one 90 out/one --before r1"},"duration_ms":100000' > /dev/null
  echo 'Check allowance: 5 min' > "$W/proj/plans/PLAN.md"
  while IFS= read -r e; do
    [ -z "$(hook PreToolUse '{"command":"'"$e"'"}')" ] || fail "quick work was refused at a spent allowance: $e"
  done << 'CALLS'
cat > b.sh <<EOF\n#!/bin/bash\n./step.sh\n./play.sh one 90 out/one\nEOF
python3 - <<EOF\nx = 1\nEOF
./build.sh
./step.sh
./play.sh --help
./play.sh one 10 out/one
N=1 ./play.sh one 90 out/one
CALLS
  for e in "$a" './play.sh two 90 out/two' 'out=\"$(N=9 ./play.sh two 90 out/two | tail)\"'; do
    hook PreToolUse '{"command":"'"$e"'"}' | grep -q '"deny"' || fail "a slow run started at a spent allowance: $e"
  done
  hook PreToolUse '{"command":"./play.sh two 90 out/two"}' | grep -q 'play\.sh. took up to 100 s with other arguments' || fail "the refusal does not say why"
  echo 'User-asked run: make test' >> "$W/proj/plans/PLAN.md"
  for a in 'make other' 'sleep 120' 'git fetch' 'make test'; do
    hook PreToolUse '{"command":"'"$a"'"}'
    hook PostToolUse '{"command":"'"$a"'"},"duration_ms":120000' | grep -o 'check allowance: that command took 120 s' || true
  done > "$W/passed"
  assert_equal "$(< "$W/passed")" "check allowance: that command took 120 s" # make other: new, so it ran and was counted
  assert_equal "$(grep -o '"outcome": "[a-z ]*"' "$W/allowance/s.log" | sort | uniq -c | tr -s ' \n' ' ')" \
    ' 6 "outcome": "counted" 3 "outcome": "not counted" 5 "outcome": "refused" '
  printf '{"hook_event_name":"UserPromptSubmit","session_id":"s","cwd":"%s","prompt":"<task-notification>done"}' "$W/proj" | python3 "$REPO/agents/worker/wait.py"
  hook PreToolUse '{"command":"make other"}' | grep -q '"deny"' || fail "a task notification gave a new allowance"
  printf '{"hook_event_name":"UserPromptSubmit","session_id":"s","cwd":"%s","prompt":"go on"}' "$W/proj" | python3 "$REPO/agents/worker/wait.py"
  [ -z "$(hook PreToolUse '{"command":"make other"}')" ] || fail "a typed prompt started no new round"
  [ "$n" -ge 40 ] || fail "only $n names found: a pattern above no longer matches"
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
  FAKE="sk-ant-oat01-not-a-real-token-$$-$(date +%s)"
  unset RUN_AGENT_USAGE_FILE RUN_AGENT_NOW RUN_AGENT_NO_RETRY
  export FAKE RUN_AGENT_HOME="$TEST_HOME/run-agent" RUN_AGENT_CRED_FILE="$TEST_HOME/credentials.json"
  if on_mac; then
    make_keychain
  else
    printf '{"claudeAiOauth":{"accessToken":"%s","expiresAt":4102444800000}}\n' "$FAKE" > "$RUN_AGENT_CRED_FILE"
  fi
}
# A keychain of the test's own, inside the throwaway home, holding the made-up login.
make_keychain() {
  local kc="$TEST_HOME/Library/Keychains/login.keychain-db" pw="scratch-$$"
  mkdir -p "$TEST_HOME/Library/Keychains"
  security create-keychain -p "$pw" "$kc"
  security unlock-keychain -p "$pw" "$kc" > /dev/null 2>&1 || true # a hosted runner may lock it
  security set-keychain-settings "$kc"
  security list-keychains -d user -s "$kc"
  security default-keychain -d user -s "$kc"
  security add-generic-password -s "Claude Code-credentials" -a "test" -A \
    -w "{\"claudeAiOauth\":{\"accessToken\":\"$FAKE\",\"expiresAt\":4102444800000}}" "$kc"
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
  run python3 "$REPO/skills/run-agent/scripts/parse.py" --window-reset
  assert_success
  assert_output --partial "$(printf '1792714801\tlive')" # rounded up to a whole second

  # the login check of the same account names one cause and its fix in its last line
  on_windows && return 0 # it runs on WSL and macOS
  local lock="$HOME/.claude/.oauth_refresh.lock"
  login_stand_ins
  login_check
  a_line '^no cause found: run again at the next prompt, before logging in$'
  a_line '^Sign-in ends: *2099-01-19 09:56 PM ET$'
  mkdir "$lock"
  touch "$lock/left"
  login_check
  a_line '^leftover lock: update, then run with --fix$'
  echo "   77 pts/3    claude --agent worker a-private-prompt" >> "$W/ps"
  login_check --fix
  assert_failure
  a_line '^  pid 77 on pts/3 \(agent worker\)$'
  refute_output --partial a-private-prompt
  assert_file_exist "$lock/left"
  echo "    1 ??       /sbin/init" > "$W/ps"
  login_check --fix
  assert_success
  assert_file_not_exist "$lock"
  assert_file_exist "$(echo "$lock".20*/left)"
  echo 90 > "$W/off"
  login_check
  a_line '^wrong clock: '
  echo 0 > "$W/off"
  echo "Sign-in ends: 2020-01-20T02:56:00.000Z" > "$W/status"
  login_check
  a_line '^login ended on 2020-01-19 09:56 PM ET: log in once, lasts about 28 days$'
  assert_equal "$(grep -c ' ET | ' "$HOME/.claude/login-check.log")" 6
  assert_equal "$(grep -c 'sk-ant\|made-up\|private' "$HOME/.claude/login-check.log")" 0
}

# login_check [--fix]: scripts/login-check.sh in the throwaway home with stand-ins for all it asks
login_check() { PATH="$W/bin:$PATH" run bash "$REPO/scripts/login-check.sh" "$@"; }

# login_stand_ins: a claude (version and sign-in end from files), a ps, a clock $W/off seconds away, an empty Keychain
login_stand_ins() {
  mkdir -p "$W/bin" "$HOME/.claude"
  printf '#!/bin/sh\ncase "$1" in --version) cat "%s/version" ;; auth) cat "%s/status" ;; esac\n' "$W" "$W" > "$W/bin/claude"
  printf '#!/bin/sh\ncat "%s/ps"\n' "$W" > "$W/bin/ps"
  printf '#!/bin/sh\nexec python3 -c "import email.utils, time; print(\\"Date: \\" + email.utils.formatdate(time.time() - $(cat "%s/off"), usegmt=True))"\n' "$W" > "$W/bin/curl"
  printf '#!/bin/sh\nexit 44\n' > "$W/bin/security"
  chmod +x "$W/bin/"*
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
  mkdir -p "$r" "$TEST_HOME/.claude" "$W/bin"
  printf '{"projects": "%s"}\n' "$TEST_HOME/files" > "$TEST_HOME/.claude/claude-config.json"
  printf '# Login\n\nAnswers: how long a login lasts\nCorrected by: login-2.md, it lasts 30 days\nResearched 2026-12-20 9:00 PM ET at commit abc1234\n' > "$r/login.md"
  printf '# Login, first try\nAnswers: how long a login lasts\nReplaced by: login.md\n' > "$r/gone.md"
  printf '# Old tests\n\n| a | table |\n\nThe suite is slow. It has 700 tests.\n' > "$r/old.md"
  printf '# Index\n' > "$r/README.md"
  printf '#!/bin/sh\ncat > /dev/null\necho call >> "%s/calls"\nprintf %s\n' "$W" \
    "'{\"result\": \"none\"}'" > "$W/bin/claude"
  chmod +x "$W/bin/claude"
  PATH="$W/bin:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "the login"
  assert_success
  a_line "files/app/plans/research/login\.md$(printf '\t')how long a login lasts Corrected by: login-2\.md, it lasts 30 days$(printf '\t')2026-12-20$(printf '\t')abc1234"
  a_line "old\.md$(printf '\t')Old tests: The suite is slow\.$(printf '\t')20"
  a_line '^\(2 of 2 files, model calls: 0,'
  refute_output --partial "gone.md"
  assert_file_not_exist "$W/calls"
  for i in $(seq 98); do echo "# File $i" > "$r/f$i.md"; done
  PATH="$W/bin:$PATH" run python3 "$REPO/planner-mcp/catalog.py" pick "the login"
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
