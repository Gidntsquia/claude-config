# Shared by test-run.bats, test-run-features.bats and release-tools.bats: a scratch repo holding a copy of the runner
# and the release tools, and the functions that write its test files. The planted bad lines are built from pieces:
# the lint reads this file too.

setup() {
  temp_home
  R="$BATS_TEST_TMPDIR/repo"
  mkdir -p "$R/test/quick" "$R/test/helpers" "$R/bin/release" "$R/.claude"
  # the runner these cases exercise: this repo's, or the one `bin/release/faults test-runner` planted a fault in
  UNDER="${TEST_RUNNER_UNDER_TEST:-$REPO/test}"
  cp "$UNDER/run" "$R/test/run"
  cp -R "$UNDER/lib" "$R/test/lib"
  cp "$UNDER/../bin/release/faults" "$UNDER/../bin/release/repeat" "$UNDER/../bin/release/trust-report" "$R/bin/release/"
  # the records every run checks (test/quick/records.bats)
  printf '## Decisions\n\n## Next\n' >"$R/ARCHITECTURE.md"
  echo "scratch" >"$R/.claude/CLAUDE.md"
}

# put <file under test/quick> <test body>: one test in a file of its own. Like tagged and mfile it writes a core
# file (`# core`), so a plain run in the scratch repo holds it.
put() { printf '# core\n# bats file_%s=feature:x\n@%s "case" {\n  %s\n}\n' tags test "$2" >"$R/test/quick/$1"; }

# list: a features.txt that matches the scratch files, unless the case wrote its own
list() {
  [ -f "$R/own-list" ] && return 0
  echo "x | the scratch feature | -" >"$R/test/features.txt"
}

# A clean environment, so the inner bats does not read the outer run's BATS_* variables.
# In CI the inner run uses bats too (TEST_ENGINE=bats), as the outer one does; a case sets TEST_ENGINE= to get the default.
# Not on Windows: bats there took 6 to 8 s to start a file of two tests (an inner run of two files took 18 s), so
# the inner runs use fastbats; the outer run stays bats, and test-engine.bats holds the two to the same verdicts.
# The result cache is off (TEST_CACHE=0) unless a case sets it: a second run in one scratch repo must run its files.
# suite [NAME=value ... --] [test/run arguments]
# tool <faults|repeat|trust-report> [NAME=value ... --] [arguments]: the same for a release tool
suite() {
  local bats vars=() engine=bats
  case "$OSTYPE" in msys*|cygwin*) engine=fast ;; esac
  while [ $# -gt 0 ]; do case "$1" in *=*) vars[${#vars[@]}]="$1"; shift ;; --) shift; break ;; *) break ;; esac; done
  bats="$REPO/test/vendor/bats-core/bin/bats"
  [ -f "$bats" ] || bats="$(PATH="${PATH#"$BATS_LIBEXEC:"}" command -v bats)"
  list
  # git and python3 are outside /usr/bin on Windows Git Bash (and python3 on some Macs)
  local t d tools=""
  for t in git python3; do d="$(command -v "$t")" && tools="$tools:${d%/*}"; done
  run env -i PATH="${bats%/*}:/usr/bin:/bin:/usr/sbin:/sbin$tools" ${SYSTEMROOT:+SYSTEMROOT="$SYSTEMROOT"} TMPDIR="$BATS_TEST_TMPDIR" HOME="$TEST_HOME" ${PYTHONPYCACHEPREFIX:+PYTHONPYCACHEPREFIX="$PYTHONPYCACHEPREFIX"} TEST_CACHE=0 ${CI:+TEST_ENGINE=$engine} ${vars[@]+"${vars[@]}"} bash "$R/${TOOL:-test/run}" "$@"
}
tool() { local TOOL="bin/release/$1"; shift; suite "$@"; }

last_line() { printf '%s\n' "$output" | tail -n 1; }

# own <coverage line...>: the case's own features.txt
own() { printf '%s\n' "$@" >"$R/test/features.txt"; : >"$R/own-list"; }
# tagged <file> <id> <count>: a file of <count> passing tests tagged feature:<id>
tagged() {
  local i=0
  echo "# core" >"$R/test/quick/$1"
  while [ "$i" -lt "$3" ]; do
    printf '# bats test_%s=feature:%s\n@%s "case %s" {\n  true\n}\n' tags "$2" test "$i" >>"$R/test/quick/$1"
    i=$((i + 1))
  done
}


# mfile <file> <tags> <test body>
mfile() { printf '# core\n# bats file_%s=%s\n@%s "case %s" {\n  %s\n}\n' tags "$2" test "$1" "$3" >"$R/test/quick/$1"; }
features_are() { printf '%s\n' "$@" >"$R/test/features.txt"; : >"$R/own-list"; }
g() { git -C "$R" -c user.name=t -c user.email=t@example.invalid -c commit.gpgsign=false "$@"; }
# a repo with one program, its feature x, and one test that reads what the program prints
fault_repo() {
  printf 'echo "total 3"\necho "extra"\n' >"$R/app.sh"
  mkdir -p "$R/test/faults/x"
  mfile a.bats feature:x '[ "$(bash "${BATS_TEST_DIRNAME}/../../app.sh" | head -n 1)" = "total 3" ]'
  list
  git init -q "$R"
  # as in the real repo: text stays LF in every clone, whatever the runner's autocrlf says (Windows)
  printf '* text eol=lf\n' >"$R/.gitattributes"
  g add .gitattributes app.sh test
  g commit -qm start
}
# fault <name> <old line> <new line> [file]: a patch file made by git itself
fault() {
  local f="${4:-app.sh}"
  sed "s/$2/$3/" "$R/$f" >"$R/changed" && cp "$R/changed" "$R/$f" && rm "$R/changed"
  g diff -- "$f" >"$R/test/faults/x/$1.patch"
  g checkout -q -- "$f"
}

# The verdicts of test/fixtures/test-engine/cases.bats, in order, as bats gives them (test/machine/test-engine.bats).
ENGINE_CASES="ok not ok ok ok not ok not ok ok ok not ok not ok not ok ok ok ok "
verdicts() { printf '%s\n' "$1" | grep -E '^(not )?ok ' | sed -E 's/ in [0-9]+ms//'; }

# usage_for <arguments>...: test/run with each refuses with its usage line
# (two tests use it, because 11 starts of test/run in one took 11.1 s of the 15 s a test has on Windows, run 50100928546)
usage_for() {
  put a.bats true
  local args
  for args in "$@"; do
    echo "case: $args"
    # shellcheck disable=SC2086
    suite $args
    assert_failure 2
    assert_output --partial "usage: test/run "
  done
}
