#!/usr/bin/env bats
# not on Windows: the Mac picture tool locks its folder with fcntl
# PHONE_KEEP: the Mac picture tool draws a test file's pictures with one Firefox. The Firefox here is a stand-in that
# answers the tool's BiDi commands (test/fixtures/phone/BidiFirefox.app) and logs its starts, sessions and tabs.

load ../helpers/common
load ../helpers/pyhost

# One Python for the file's runs of the tool (test/helpers/pyhost.bash), called by its path: the stand-in Firefox, which
# PATH finds a python3 for, is killed by its pid and so must be a process of its own.
setup_file() {
  local path="$PATH"
  pyhost_start
  PATH="$path"; export PY="${PYHOST_DIR:+$PYHOST_DIR/bin/}python3"
}
teardown_file() { pyhost_stop; }

setup() {
  case "$(uname -s)" in MINGW*|MSYS*) skip "the Mac picture tool locks its folder with fcntl";; esac
  W="$BATS_TEST_TMPDIR"
  export PHONE_FIREFOX_APP="$REPO/test/fixtures/phone/BidiFirefox.app" BIDI_FF_LOG="$W/ff.log" TMPDIR="$W/tmp"
  export PHONE_SETTLE_MS=0 PHONE_STARTS_LOG="$W/starts"
  unset PHONE_KEEP PHONE_OVERLAY_SCROLLBARS
  mkdir -p "$W/tmp" "$W/out"; : > "$BIDI_FF_LOG"
  BIDI="$REPO/local-tools/macos/phone-bidi.py"
}

teardown() {
  [ -n "${W:-}" ] || return 0
  [ ! -e "$W/keep/firefox.json" ] || "$PY" "$BIDI" --stop "$W/keep" >/dev/null 2>&1 || true
  local p; for p in $(sed -n 's/^start //p' "$BIDI_FF_LOG" 2>/dev/null); do kill -9 "$p" 2>/dev/null || true; done
}

shot() { without_bats_fds "$PY" "$BIDI" "$W/out/$1" "http://127.0.0.1:9/$1"; }
count() { grep -c "^$1" "$BIDI_FF_LOG" || true; }
alive() { kill -0 "$1" 2>/dev/null; }
dead() { ! alive "$1"; }
gone() { wait_until 3 dead "$1"; }

# bats test_tags=feature:phone-mac-tool
@test "PHONE_KEEP: three pictures come from one Firefox start, each with its own session and tab, and --stop ends it" {
  export PHONE_KEEP="$W/keep"
  for n in a b c; do
    run shot "$n"
    assert_success
    assert_output "png $W/out/$n.png 780x240"
  done
  assert_equal "$(count start)" 1
  assert_equal "$(count session)" 3
  assert_equal "$(grep -c '^closed t' "$BIDI_FF_LOG")" 3
  assert_equal "$(count end)" 3
  assert_equal "$(wc -l < "$PHONE_STARTS_LOG" | tr -d ' ')" 1    # the starts log counts starts, not pictures
  pid="$(sed -n 's/^start //p' "$BIDI_FF_LOG")"
  alive "$pid"
  prof="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["prof"])' "$W/keep/firefox.json")"
  [ -d "$prof" ] && [ "$(dirname "$prof")" = "$W/keep" ]
  run "$PY" "$BIDI" --stop "$W/keep"
  assert_success
  gone "$pid"
  [ ! -e "$prof" ] && [ ! -e "$W/keep/firefox.json" ]
}

# bats test_tags=feature:phone-mac-tool
@test "PHONE_KEEP: a kept Firefox that died, or one started with other scroll bars, is replaced and the picture still comes" {
  export PHONE_KEEP="$W/keep"
  run shot a; assert_success
  first="$(sed -n 's/^start //p' "$BIDI_FF_LOG")"
  kill -9 "$first"; gone "$first"
  run shot b
  assert_success
  assert_output "png $W/out/b.png 780x240"
  assert_equal "$(count start)" 2
  second="$(sed -n 's/^start //p' "$BIDI_FF_LOG" | tail -n 1)"
  PHONE_OVERLAY_SCROLLBARS=0 run shot c
  assert_success
  assert_equal "$(count start)" 3
  gone "$second"                                 # one kept Firefox at a time: the old one is killed, not left
  assert_equal "$(ls -d "$W"/keep/phone-ff-* | wc -l | tr -d ' ')" 1
}

# bats test_tags=feature:phone-mac-tool
@test "PHONE_KEEP: a page that fails leaves the kept Firefox for the next picture; without PHONE_KEEP none is left" {
  export PHONE_KEEP="$W/keep"
  run shot a; assert_success
  run shot refused
  assert_failure
  assert_output --partial "phone-shot.sh: no picture: BiDi browsingContext.navigate"
  run shot b; assert_success
  assert_equal "$(count start)" 1
  "$PY" "$BIDI" --stop "$W/keep"
  unset PHONE_KEEP
  run shot d
  assert_success
  assert_equal "$(count start)" 2
  gone "$(sed -n 's/^start //p' "$BIDI_FF_LOG" | tail -n 1)"
  [ -z "$(ls -d "$W"/tmp/phone-ff-* "$W"/keep/phone-ff-* 2>/dev/null)" ]
}

# bats test_tags=feature:phone-mac-tool
@test "PHONE_KEEP: the tool run with no arguments names both of its forms, the picture and --stop" {
  run "$PY" "$BIDI"
  assert_equal "$status" 2
  assert_output "usage: phone-bidi.py <out-base> <url> | phone-bidi.py --stop <folder>"
}
