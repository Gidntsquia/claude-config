#!/usr/bin/env bats
# not on Windows: phone-shot.sh takes its pictures with Playwright or the Mac's Firefox, which the Windows runner lacks
# phone-shot.sh on Linux and WSL when Playwright is missing: the headless Firefox it falls back to. The Firefox here
# is a stand-in that records its arguments (test/fixtures/phone/fallback-firefox).

load ../helpers/common

setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "phone-shot.sh takes its pictures with Playwright or the Mac's Firefox, which the Windows runner lacks";;
    Darwin) skip "on macOS phone-shot.sh draws with phone-bidi.py and has no fallback";;
  esac
  temp_home
  W="$TEST_HOME/w"; mkdir -p "$W/out"
  echo '<!doctype html><p>page</p>' > "$W/p.html"
  export PHONE_FALLBACK_FIREFOX="$REPO/test/fixtures/phone/fallback-firefox" FF_ARGS_LOG="$W/args"
  unset FF_HANG PHONE_FF_WAIT
}

# a scratch home and a PATH without node: Playwright cannot be found, as on a machine that lacks it
shot() { without_bats_fds env PATH=/usr/bin:/bin bash "$REPO/local-tools/common/phone-shot.sh" "$W/out/$1" html "$W/p.html" 2>/dev/null; }
profile_of() { awk -v n="$1" '$0 == "--" { k++; next } k == n - 1 && p { print; exit } { p = ($0 == "--profile") }' "$FF_ARGS_LOG"; }

# bats test_tags=feature:phone-pictures
@test "the fallback Firefox gets a profile folder of its own and --no-remote, so two at once cannot wait on each other" {
  run shot a
  assert_success
  assert_output "png $W/out/a.png 390x844"
  run shot b
  assert_success
  assert_equal "$(grep -c -x -e '--no-remote' "$FF_ARGS_LOG")" 2
  one="$(profile_of 1)"; two="$(profile_of 2)"
  [ -n "$one" ] && [ -n "$two" ] && [ "$one" != "$two" ] || { cat "$FF_ARGS_LOG"; false; }
  [ ! -e "$one" ] && [ ! -e "$two" ]      # each profile went with its run's scratch folder
}

# bats test_tags=feature:phone-pictures
@test "a fallback Firefox that never ends is ended after PHONE_FF_WAIT seconds and the run says it has no picture" {
  export FF_HANG=1 PHONE_FF_WAIT=0.3
  run shot c
  assert_failure
  assert_output "phone-shot.sh: firefox fallback produced no file"
  [ ! -e "$W/out/c.png" ]
  run kill -0 "$(cat "$FF_ARGS_LOG.pid")"
  assert_failure
}
