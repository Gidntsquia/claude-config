#!/usr/bin/env bash
# usage: suite.sh [--cases] [-v]
# The guard's own suite (hooks/usage-guard/test.sh) with its hook calls made in one python process.
# The cases are that file's, read as it is now; nothing in the guard's folder is changed. A copy is made in a
# scratch folder with these things swapped: HERE names the real folder, the file's own hook() becomes hook_proc()
# (a real process per call, still used by its "hook call under 200 ms" case), and a new hook() sends each case to
# hook_driver.py, which imports the guard once. If the file changes so that a swap no longer fits, this fails and
# says which. --cases leaves out two things that test/machine/usage-guard.bats, which runs the file whole and
# unchanged, keeps: the file's last step, the replay of this machine's real session logs (most of its time), and the
# verdict on "hook call under 200 ms", a wall-clock measure that fails when every core is busy with other test files.
# One more swap, in both forms: the R11 cases take their "now" from noon of the day, not the clock, and a case is added
# where a confirmation crosses midnight (the guard's folder is edited by the user only, so the fix is made in the copy).
set -u
FIX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GUARD_DIR="$(cd "$FIX/../../../hooks/usage-guard" && pwd)" || exit 2
replay=1; [ "${1:-}" = --cases ] && { replay=0; shift; }
W="$(mktemp -d)" || exit 2
trap 'rm -rf "$W"' EXIT

awk -v replay="$replay" -v here="$GUARD_DIR" -v driver="$FIX/hook_driver.py" '
  /^HERE=/ && !h { print "HERE=\047" here "\047"; h = 1; next }
  /^hook\(\) \{$/ && !k { print "hook_proc() {"; k = 1; next }
  /^bash_as\(\) / && !d {
    d = 1
    print "coproc DRV { exec python3 \047" driver "\047 \"$HERE\" \"$T/req\" \"$T/rep\" 2>\"$T/driver.err\"; }"
    print "hook() {"
    print "  if [ \"${HOOK_PROC:-0}\" = 1 ]; then hook_proc \"$@\"; return 0; fi"
    print "  local at=\"$1\" tool=\"$2\" cwd=\"$3\"; shift 3"
    print "  local fields=() extra=()"
    print "  while [ $# -gt 0 ]; do [ \"$1\" = \"--\" ] && { shift; extra=(\"$@\"); break; }; fields+=(\"$1\"); shift; done"
    print "  printf \047%s\\0\047 \"$PWD\" \"$at\" \"$tool\" \"$cwd\" \"${SESSION:-s1}\" \"${AGENT_ID:-}\" \"${EVENT:-PreToolUse}\" \"${LIVE:-0}\" \"${#fields[@]}\" \"${fields[@]}\" \"${extra[@]}\" > \"$T/req\""
    print "  echo go >&\"${DRV[1]}\""
    print "  if IFS= read -r RC <&\"${DRV[0]}\"; then OUT=$(<\"$T/rep\"); else RC=99; OUT=\"the hook driver stopped: $(cat \"$T/driver.err\")\"; fi"
    print "  [ \"$VERBOSE\" = 1 ] && [ -n \"$OUT\" ] && echo \"      [$RC] $OUT\""
    print "  return 0"
    print "}"
  }
  /^t0=\$\(date \+%s%N\); for i in .*; do bash_as worker / && !t { t = sub(/; do bash_as worker /, "; do HOOK_PROC=1 bash_as worker ") }
  # the clock: N0 was `date +%s`, and its resends 11 and 20 minutes on fell on the next day from 11:40 PM ET. Noon of
  # $DAY instead, and one more case, a confirmation that does cross midnight. Skipped once test.sh has its own fix.
  /^setcount 12; N0=\$\(date \+%s\)$/ && !n { n = 1; print "setcount 12; N0=$(TZ=America/New_York date -d \"$DAY 12:00\" +%s)"; next }
  n && /a different big command is asked on its own \(R11\)/ && !x {
    x = 1; print
    print "NEXT=$(TZ=America/New_York date -d \"$DAY +1 day\" +%F); N1=$(TZ=America/New_York date -d \"$DAY 23:55\" +%s)"
    print "setcount 12; echo 12 > \"$S/assistant-agent/$NEXT.count\""
    print "bash_as worker \"$big\" -- --now \"$N1\"; blocks \"asked at 11:55 PM (R11)\" \"this takes 11 of your 18 left today\""
    print "bash_as worker \"$big\" -- --now $((N1 + 540)); allows \"sent again at 12:04 AM, the next day: runs (R11)\""
    print "is \"its 11 are counted on the new day\" \"$(cat \"$S/assistant-agent/$NEXT.count\")\" 23"
    print "is \"and the day before keeps its count\" \"$(count)\" 12"
    print "rm -f \"$S/assistant-agent/$NEXT.count\""
    next
  }
  /^AA=\$\(ls -d / && !r { r = 1; if (!replay) { print "AA=\"\""; next } }
  /^\[ "\$ms" -lt 200 \] / && !m { m = 1; if (!replay) next }
  { print }
  END {
    if (!h) print "suite.sh: no HERE= line in test.sh" > "/dev/stderr"
    if (!k) print "suite.sh: no hook() in test.sh" > "/dev/stderr"
    if (!d) print "suite.sh: no bash_as() in test.sh" > "/dev/stderr"
    if (!t) print "suite.sh: no timing loop in test.sh" > "/dev/stderr"
    if (!r) print "suite.sh: no replay step in test.sh" > "/dev/stderr"
    if (!m) print "suite.sh: no 200 ms verdict in test.sh" > "/dev/stderr"
    exit !(h && k && d && t && r && m)
  }' "$GUARD_DIR/test.sh" > "$W/test.sh" || exit 2
bash "$W/test.sh" "$@"
