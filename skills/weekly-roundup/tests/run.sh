#!/usr/bin/env bash
# One command: run.sh  -> docker setup, image, S1-S4 in two containers, check.py, Firefox.
#   run.sh --interactive   open one terminal per container; you run the scenarios.
# Each run spends real tokens on this account.
set -uo pipefail
T="$(cd "$(dirname "$0")" && pwd)"
SKILL="$(dirname "$T")"
OUT="$T/out"
. "$T/root.sh"
CREDS="$HOME/.claude/.credentials.json"
SK=/root/.claude/skills/weekly-roundup
CREATED=() # the throwaway artifacts, listed at the end
ARCHIVE="" # the scenario's archive page
WEEK=""    # the scenario's week page
RUN=1      # the scenario's next run

log() { echo "[$(date +%H:%M:%S)] $*"; }

prepare() {
  if ! "$T/setup_docker.sh" > /dev/null; then
    echo "docker setup failed"
    exit 1
  fi
  run_docker build -q -t roundup-test -f "$T/Dockerfile" "$SKILL" > /dev/null || exit 1
  python3 "$T/make_fixtures.py" --expected "$T/expected.json" || exit 1
  as_root rm -rf "${OUT:?}" # files copied out of a container may be root's
  mkdir -p "$OUT"
}

# login_json: of this machine's ~/.claude.json only the account fields claude needs to log in
login_json() {
  python3 - << 'EOF'
import json
from pathlib import Path

config = json.loads(Path("~/.claude.json").expanduser().read_text())
login = {key: config[key] for key in ("oauthAccount", "userID") if key in config}
print(json.dumps({**login, "hasCompletedOnboarding": True}))
EOF
}

# start: fresh containers; credentials copied in at start, never into the image
start() {
  local m
  for m in a b; do
    run_docker rm -f "machine-$m" > /dev/null 2>&1
    run_docker run -d --name "machine-$m" --hostname "machine-$m" roundup-test > /dev/null || exit 1
    run_docker exec "machine-$m" mkdir -p /root/.claude
    run_docker cp "$CREDS" "machine-$m:/root/.claude/.credentials.json"
    run_docker exec "machine-$m" chmod 600 /root/.claude/.credentials.json
    if [ -f "$HOME/.claude.json" ]; then
      login_json > "$OUT/.cj.json"
      run_docker cp "$OUT/.cj.json" "machine-$m:/root/.claude.json"
      rm -f "$OUT/.cj.json"
    fi
    run_docker exec "machine-$m" python3 "$SK/tests/make_fixtures.py" "$m" > /dev/null || exit 1
  done
}

# cc <machine> <logfile> <prompt>: interactive claude in tmux inside the container (cc.sh), because headless claude has
# no Artifact tool. Prints the URL claude wrote to /tmp/cc.done.
cc() {
  local u
  u=$(run_docker exec "machine-$1" bash "$SK/tests/cc.sh" "/tmp/cc.log" "$3" 2> "$2.err" | tail -1)
  run_docker cp "machine-$1:/tmp/cc.log" "$2" >> "$2.err" 2>&1
  [ -s "$2.err" ] || rm -f "$2.err"
  grep -Eo 'https://claude\.ai/[^ )>"]+' <<< "$u" | tail -1
}

PREAMBLE="Do not ask questions. The archive_url to use is the one in $SK/state.json, NOT the URL written in SKILL.md; use it everywhere SKILL.md mentions the archive. If a step needs a human, choose sensibly."

# make_archive <scenario>: machine A publishes an empty throwaway archive
make_archive() {
  local s="$1" u
  u=$(cc a "$OUT/$s/archive.log" "Build an empty Roundup Archive page and publish it as a NEW artifact (no url). Run: echo '[]' > $SK/archive_weeks.json && python3 $SK/build_archive.py --out /tmp/archive.html ; then publish /tmp/archive.html with the Artifact tool (icon: calendar, no capabilities). Print the artifact URL as the very last line, nothing after it.")
  if [ -z "$u" ]; then
    echo "no archive URL for $s (see $OUT/$s/archive.log)"
    return 1
  fi
  CREATED+=("$s archive: $u")
  ARCHIVE="$u"
  local m
  for m in a b; do
    run_docker exec "machine-$m" bash -c "echo '{\"last_run\":\"2026-10-04\",\"last_artifact_url\":\"\",\"archive_url\":\"$u\",\"last_cap_usage_pct\":0}' > $SK/state.json; echo '[]' > $SK/archive_weeks.json"
  done
}

# person_for <machine> <run#>: A's usage is Jet, B's is Jaxon, spelled differently per run
person_for() {
  case "$1$2" in
    a1) echo "Jet" ;;
    a2) echo "jett" ;;
    a*) echo "jet Lee" ;;
    b1) echo "Jaxson" ;;
    b*) echo "jax" ;;
  esac
}

# run_roundup <scenario> <machine> <cap|keep>
run_roundup() {
  local s="$1" m="$2" cap="$3" cap_text="cap-pct is $3." extra="" u who
  [ "$cap" != keep ] || cap_text="No new cap-pct: keep the stored one (omit --cap-pct)."
  who=$(person_for "$m" "$RUN")
  [ "$s" != S4 ] || extra=" Whatever the fixtures show, include exactly one \"Things fixed\" entry for this machine (first run: write one from the fixture commit history; rerun: rewrite it, replacing the old one listed in rewrite.fixed), with data-fixed-id on it. Quote the script's rewrite value verbatim in your report."
  u=$(cc "$m" "$OUT/$s/$m-$RUN.log" "$PREAMBLE Run /weekly-roundup for this week. $cap_text The usage on this machine belongs to: $who (pass exactly that text as --person). Assign features yourself.$extra Publish the week page (a joining run if the archive already lists this week) and update the archive. Write your full report to the user (what you replaced or added, as SKILL.md says) BEFORE the final step; then print the week page URL as the very last line, nothing after it.")
  RUN=$((RUN + 1))
  if [ -z "$u" ]; then
    echo "$s/$m: no URL (see $OUT/$s/)"
    return 1
  fi
  [ "$u" = "$WEEK" ] || CREATED+=("$s week page: $u")
  WEEK="$u"
}

# fetch_week <scenario>
fetch_week() {
  local s="$1"
  cc a "$OUT/$s/fetch.log" "Read the artifact $WEEK with the Artifact tool (action read), then run: cp <the saved file path from the result> /tmp/week.html . Print DONE as the last line." > /dev/null
  run_docker cp machine-a:/tmp/week.html "$OUT/$s/week.html"
}

# fetch_archive <scenario>: the throwaway archive page, to check the week is listed once
fetch_archive() {
  local s="$1"
  cc a "$OUT/$s/fetch-archive.log" "Read the artifact $ARCHIVE with the Artifact tool (action read), then run: cp <the saved file path from the result> /tmp/archive-out.html . Print DONE as the last line." > /dev/null
  run_docker cp machine-a:/tmp/archive-out.html "$OUT/$s/archive.html"
}

# scenario <name> "machine:cap" ...
scenario() {
  local s="$1" step m last
  shift
  mkdir -p "$OUT/$s"
  RUN=1
  WEEK=""
  log "== $s: $*"
  start
  make_archive "$s" || return 1
  for step in "$@"; do
    run_roundup "$s" "${step%%:*}" "${step##*:}" || return 1
  done
  fetch_week "$s"
  [ "$s" = S4 ] && fetch_archive "$s"
  for m in a b; do
    last=$(ls "$OUT/$s"/$m-*.log 2> /dev/null | tail -1)
    [ -n "$last" ] && cp "$last" "$OUT/$s/$m.log"
  done
}

# by_hand: a terminal on each container
by_hand() {
  local m
  start
  for m in a b; do
    "$HOME/.claude/local-tools/term-open.sh" "machine$m" "$T" "wsl.exe -u root -- docker exec -it -e IS_SANDBOX=1 machine-$m claude --dangerously-skip-permissions"
  done
  echo "Run the four scenarios of README.md by hand in the two terminals. Save the week pages to out/S1..S4/week.html, and"
  echo "of S4 also the archive page (archive.html) and the second run's log (a-2.log). Then: python3 $T/check.py"
}

# wanted <scenario>: ONLY=S4 run.sh runs just that one (the others' week.html are then absent and check.py reports them)
wanted() { [ -z "${ONLY:-}" ] || [ "$ONLY" = "$1" ]; }

main() {
  local result firefox="/mnt/c/Program Files/Mozilla Firefox/firefox.exe"
  prepare
  if [ "${1:-}" = --interactive ]; then
    by_hand
    exit 0
  fi
  wanted S1 && scenario S1 a:40 b:55
  wanted S2 && scenario S2 b:55 a:40
  wanted S3 && scenario S3 a:40 b:55 a:keep
  wanted S4 && scenario S4 a:40 a:keep

  python3 "$T/check.py"
  result=$?
  [ -f "$OUT/S3/week.html" ] && "$firefox" -new-window "$(wslpath -w "$OUT/S3/week.html")" &
  echo
  echo "Throwaway artifacts created (delete them yourself; nothing was deleted):"
  printf '  %s\n' ${CREATED[@]+"${CREATED[@]}"}
  exit "$result"
}

main "$@"
