#!/usr/bin/env bash
# usage: suite.sh [--cases] [-v]
# The guard's own suite (hooks/usage-guard/test.sh) with its hook calls made in one python process.
# The cases are that file's, read as it is now; nothing in the guard's folder is changed. A copy is made in a
# scratch folder with these things swapped: HERE names the real folder, the file's own hook() becomes hook_proc()
# (a real process per call, still used by its "hook call under 200 ms" case), and the hook() of hook.bash sends each case
# to hook_driver.py, which imports the guard once. If the file changes so that a swap no longer fits, this fails and
# says which. On a Mac the copy also runs without `set -u` (bash 3.2 calls an empty array unbound) and gets gnu.bash.
# --cases leaves out two things that test/machine/usage-guard.bats, which runs the file whole and
# unchanged, keeps: the file's last step, the replay of this machine's real session logs (most of its time), and the
# verdict on "hook call under 200 ms", a wall-clock measure that fails when every core is busy with other test files.
set -u
FIX="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
GUARD_DIR="$(cd "$FIX/../../../hooks/usage-guard" && pwd)" || exit 2
replay=1
[ "${1:-}" = --cases ] && {
  replay=0; shift
}
W="$(mktemp -d)" || exit 2
trap 'rm -rf "$W"' EXIT
mac=0
[ "$(uname -s)" != Darwin ] || mac=1

awk -v mac="$mac" -v replay="$replay" -v here="$GUARD_DIR" -v fixtures="$FIX" '
  mac && $0 == "set -u" { print ". \047" fixtures "/gnu.bash\047"; next }
  # /var is a link on a Mac, and a project log folder is named by the real path
  mac && /^T="\$\(mktemp -d\)"/ { sub(/\$\(mktemp -d\)/, "$(cd \"$(mktemp -d)\" \\&\\& pwd -P)") }
  /^HERE=/ && !h { print "HERE=\047" here "\047"; h = 1; next }
  /^hook\(\) \{$/ && !k { print "hook_proc() {"; k = 1; next }
  /^bash_as\(\) / && !d {
    d = 1
    print "mkfifo \"$T/ask\" \"$T/answer\""
    print "python3 \047" fixtures "/hook_driver.py\047 \"$HERE\" \"$T/req\" \"$T/rep\" < \"$T/ask\" > \"$T/answer\" 2> \"$T/driver.err\" &"
    print "exec 8> \"$T/ask\" 9< \"$T/answer\""
    print ". \047" fixtures "/hook.bash\047"
  }
  /^t0=\$\(date \+%s%N\); for i in .*; do bash_as worker / && !t { t = sub(/; do bash_as worker /, "; do HOOK_PROC=1 bash_as worker ") }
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
"$BASH" "$W/test.sh" "$@"
