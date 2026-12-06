#!/usr/bin/env bats
# Moved here from test/quick/run-agent-reset.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: run-agent needs tmux, which Windows Git Bash lacks
# The five-hour window reset when the usage API is unreachable or answers 429, and where the API token comes from.
# Frozen clock 2026-10-22 6:00 PM ET; the fake API resets at 8:20 PM ET.
load ../helpers/common
load ../helpers/run-agent

setup() {
  ra_setup; ra_clock; export RUN_AGENT_NO_RETRY=1
  P="$RA_SRC/parse.py"
  A=$(( RUN_AGENT_NOW + 18000 ))
  AT9='"at":1792717200,"at_text":"at 9pm","at_shown":"9:00 PM ET (at 9pm, in 3h 0m)","run":"S worker . --at 1792717200 --at-text '"'"'at 9pm'"'"'"'
  ASSUMED_WIN="{\"at\":$A,\"at_text\":\"after window\",\"at_shown\":\"11:00 PM ET assumed (now + 5 h) (after window, in 5h 0m)\",\"reset\":$A,\"reset_shown\":\"11:00 PM ET (assumed (now + 5 h))\",\"reset_note\":\"assumed (now + 5 h)\",\"run\":\"S worker . --at $A --at-text 'after window' --window\"}"
}
teardown() { ra_teardown; }

# bats file_tags=feature:run-agent

# one live answer, which run-agent saves in its state folder
prime_cache() { ra --parse 'worker at 9pm' >/dev/null 2>&1 && [ -s "$RUN_AGENT_HOME/usage-reset.json" ]; }
# no cached reset: a state folder of its own, session transcripts under <1>
nocache() { local p="$1"; shift; RUN_AGENT_HOME="$T/home-nocache" RUN_AGENT_PROJECTS="$p" RUN_AGENT_USAGE_FILE="status:429" "$@"; }
# a session transcript: <timestamp> <file mtime epoch>
session() { mkdir -p "$T/proj/x" "$T/proj-empty"; printf '{"type":"x","timestamp":"%s"}\n' "$1" > "$T/proj/x/a.jsonl"; mtime "$2" "$T/proj/x/a.jsonl"; }
# does oauth_token() return <want>? prints yes or no, never the token
tokis() { python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import parse; print("yes" if parse.oauth_token() == (sys.argv[2] or None) else "no")' "$RA_SRC" "$1"; }
# a fake Keychain command (records each call), one that cannot read, a fresh and an expired credentials file
creds() {
  mkdir -p "$T/secbin" "$T/nosec"
  printf '#!/bin/sh\necho called >> "%s"\n[ "$1 $2 $3 $4" = "find-generic-password -s Claude Code-credentials -w" ] || exit 9\necho "{\\"claudeAiOauth\\":{\\"accessToken\\":\\"tok-keychain-SECRET\\"}}"\n' "$T/sec.calls" > "$T/secbin/security"
  printf '#!/bin/sh\nexit 44\n' > "$T/nosec/security"
  chmod +x "$T/secbin/security" "$T/nosec/security"
  python3 -c 'import json,sys,time; json.dump({"claudeAiOauth":{"accessToken":"tok-file-SECRET","expiresAt":int((time.time()+3600)*1000)}}, open(sys.argv[1],"w")); json.dump({"claudeAiOauth":{"accessToken":"tok-old-SECRET","expiresAt":int((time.time()-86400)*1000)}}, open(sys.argv[2],"w"))' "$T/cred-fresh.json" "$T/cred-old.json"
}

@test "/run-agent after window with no live answer is now + 5 h, assumed, whatever the cache or the sessions say" {
  prime_cache
  session 2026-10-22T18:30:00.000Z "$RUN_AGENT_NOW"
  echo "case: API unreachable, a cached reset"
  RUN_AGENT_USAGE_FILE="$T/no-such-usage.json" pcheck 'worker after window' "$ASSUMED_WIN"
  echo "case: API at 429, a cached reset"
  RUN_AGENT_USAGE_FILE="status:429" pcheck 'worker after window' "$ASSUMED_WIN"
  echo "case: API at 429, no cache, a running session"
  nocache "$T/proj" pcheck 'worker after window' "$ASSUMED_WIN"
}

# old: reset: 429 retried (1 s + 3 s) then cached (4 s)
@test "a 429 answer is retried after 1 s and 3 s, then the cached reset is shown" {
  prime_cache
  local t0 dt
  t0=$(date +%s)
  run env -u RUN_AGENT_NO_RETRY RUN_AGENT_USAGE_FILE="status:429" python3 "$P" --reset-shown
  dt=$(( $(date +%s) - t0 ))
  assert_output "8:20 PM ET (cached)"
  [ "$dt" -ge 3 ]
  [ "$dt" -le 8 ]
}
