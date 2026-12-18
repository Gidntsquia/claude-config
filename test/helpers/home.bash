# temp_home: give the test a home of its own under $BATS_TEST_TMPDIR and export it as HOME and TEST_HOME.
# Tests write "$TEST_HOME"; the lint in test/run refuses `$HOME` and `~` outside this file, so no test can
# read or change the home of the person running the suite. REAL_HOME is the home the suite started in, for
# the few machine tests that must prove they left it alone.
temp_home() {
  [ -n "${REAL_HOME:-}" ] || REAL_HOME="$HOME"
  [ -d "$BATS_TEST_TMPDIR/home" ] || mkdir -p "$BATS_TEST_TMPDIR/home"
  TEST_HOME="$(cd "$BATS_TEST_TMPDIR/home" && pwd -P)"
  export REAL_HOME TEST_HOME HOME="$TEST_HOME"
  # macOS: /usr/bin/python3 keeps its compiled modules under $HOME/Library/Caches, so in a new home every python
  # start compiled them again (half the CPU of a run-agent call). One cache per test file, outside every home.
  case "${OSTYPE:-}" in darwin*) export PYTHONPYCACHEPREFIX="$BATS_RUN_TMPDIR/pycache" ;; esac
}

# native_home: after temp_home, on Windows Git Bash, spell the home as install.sh writes paths there (C:/..., from
# `cygpath -m`). Git Bash and Windows Python both open that form and print it alike, so a test can compare a path
# a Windows program printed with "$TEST_HOME/...". Elsewhere it changes nothing. Not for a test that puts
# "$TEST_HOME/..." on PATH: the colon splits the entry.
native_home() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) TEST_HOME="$(cygpath -m "$TEST_HOME")"; export TEST_HOME HOME="$TEST_HOME" ;;
  esac
}
