#!/usr/bin/env bats
# Moved here from test/quick/records.bats: over 5 s there (docs/test-speed.md lists each test).
# The records a new session reads (ARCHITECTURE.md, .claude/CLAUDE.md, the README status line) and the checks
# test/run holds them to. The runner cases use a copy of test/run in a scratch repo, as test-run.bats does.

# bats file_tags=feature:test-runner

load ../helpers/common

setup() {
  temp_home
  R="$BATS_TEST_TMPDIR/repo"
  mkdir -p "$R/test/quick" "$R/test/helpers" "$R/.claude" "$R/test/results"
  UNDER="${TEST_RUNNER_UNDER_TEST:-$REPO/test}"
  cp "$UNDER/run" "$R/test/run"
  cp -R "$UNDER/lib" "$R/test/lib"
  mkdir -p "$R/bin/release"
  cp "$UNDER/../bin/release/trust-report" "$R/bin/release/"
  printf '# bats file_%s=feature:x\n@%s "case" {\n  true\n}\n' tags test >"$R/test/quick/a.bats"
  echo "x | the scratch feature | -" >"$R/test/features.txt"
  arch "One part lives in \`test/\`."
  echo "scratch" >"$R/.claude/CLAUDE.md"
}

# arch <body line> [<decision lines> [<next lines>]]
arch() {
  local i
  {
    printf '# Architecture\n\n%s\n\n## Decisions\n\n' "$1"
    i=0; while [ "$i" -lt "${2:-1}" ]; do i=$((i + 1)); echo "- decision $i"; done
    printf '\n## Next\n\n'
    i=0; while [ "$i" -lt "${3:-1}" ]; do i=$((i + 1)); echo "- next $i"; done
  } >"$R/ARCHITECTURE.md"
}

suite() {
  local bats
  bats="$REPO/test/vendor/bats-core/bin/bats"
  [ -f "$bats" ] || bats="$(PATH="${PATH#"$BATS_LIBEXEC:"}" command -v bats)"
  run env -i PATH="$(dirname "$bats"):/usr/bin:/bin:/usr/sbin:/sbin" TMPDIR="$BATS_TEST_TMPDIR" HOME="$TEST_HOME" bash "$R/${TOOL:-test/run}" "$@"
}

last_line() { printf '%s\n' "$output" | tail -n 1; }

@test "test/run: a records page that names a missing path, is over its cap, lacks a section or is missing fails the run" {
  echo "case: ARCHITECTURE.md names two missing paths"
  arch "The tool is in \`bin/gone.sh\`; see [notes](docs/none.md)."
  suite
  assert_failure 1
  assert_line "records: ARCHITECTURE.md:3: names bin/gone.sh, which does not exist"
  assert_line "records: ARCHITECTURE.md:3: names docs/none.md, which does not exist"
  echo "case: 21 Decisions lines, 11 Next lines"
  arch "x" 21 11
  suite
  assert_failure 1
  assert_a_line_matches '## Decisions has 21 lines, at most 20'
  assert_a_line_matches '## Next has 11 lines, at most 10'
  echo "case: CLAUDE.md imports a file that is not there"
  arch "x"
  echo "@../AGENTS.md" >"$R/.claude/CLAUDE.md"
  suite
  assert_failure 1
  assert_line "records: .claude/CLAUDE.md:1: names ../AGENTS.md, which does not exist"
  echo "case: no Decisions section, CLAUDE.md of 61 lines"
  printf '## Next\n' >"$R/ARCHITECTURE.md"
  i=0; : >"$R/.claude/CLAUDE.md"; while [ "$i" -lt 61 ]; do i=$((i + 1)); echo "line $i" >>"$R/.claude/CLAUDE.md"; done
  suite
  assert_failure 1
  assert_line "records: ARCHITECTURE.md has no ## Decisions section"
  assert_line "records: .claude/CLAUDE.md has 61 lines, at most 60"
  echo "case: both pages missing"
  rm "$R/ARCHITECTURE.md" "$R/.claude/CLAUDE.md"
  suite
  assert_failure 1
  assert_line "records: ARCHITECTURE.md is missing"
  assert_line "records: .claude/CLAUDE.md is missing"
}

# status <system> <date|version|failed|total|skipped>: a recorded full run
status() { echo "$2|by hand" >"$R/test/results/full-$1.txt"; }
status_line_of() {
  run bash -c 'RESULTS="$1/test/results"; . "$1/test/lib/status.bash"; status_line' _ "$R"
}

@test "test/run: a TESTING.md over 80 lines fails the run; 80 passes" {
  i=0; : >"$R/TESTING.md"; while [ "$i" -lt 80 ]; do i=$((i + 1)); echo "line $i" >>"$R/TESTING.md"; done
  suite
  assert_success
  echo "one more" >>"$R/TESTING.md"
  suite
  assert_failure 1
  assert_line "records: TESTING.md has 81 lines, at most 80: it is the one page about the tests"
  assert_line "FAILED records: TESTING.md has 81 lines, at most 80: it is the one page about the tests"
}

@test "bin/release/trust-report all: runs every tier, records this system's result and rewrites the README status line" {
  case "$(uname -s)" in Darwin|MINGW*|MSYS*) ;; Linux) grep -qx 'ID=ubuntu' /etc/os-release || skip "status line names Ubuntu only" ;; esac
  printf '<!-- trust-report:start -->\n<!-- trust-report:end -->\n' >"$R/TESTING.md"
  printf '# title\n\n[Last full run: never](TESTING.md)\n\nrest\n' >"$R/README.md"
  TOOL=bin/release/trust-report suite all
  assert_success
  assert_line "PASS 1 tests"
  run cat "$R/README.md"
  assert_a_line_matches '^\[Last full run: 20[0-9-]+, .*all 1 tests passed.*\]\(TESTING\.md\)$'
  assert_line "rest"
  refute_output --partial "never"
  assert_a_line_matches '^# title$'
}
