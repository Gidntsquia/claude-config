#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The run report taken with the real phone-shot.sh (a real browser, headless): every screen is one phone screen.
load ../helpers/common
load ../helpers/autopilot

setup() {
  ap_setup
  export AUTOPILOT_PHONE_SHOT="$REPO/local-tools/common/phone-shot.sh"
  # the real tool finds its browser (node and Playwright, or Firefox) under the real home; autopilot itself writes
  # only under AUTOPILOT_HOME and the scratch project
  export HOME="$REAL_HOME"
  echo '<!doctype html><p>probe</p>' > "$T/probe.html"
  "$AUTOPILOT_PHONE_SHOT" "$T/probe" html "$T/probe.html" 2>/dev/null | grep -q " 780x1688$" || skip "phone-shot.sh has no 2x browser on this machine"
}
teardown() { ap_teardown; }

size() { python3 -c 'import struct,sys; b=open(sys.argv[1],"rb").read(24); print("%dx%d" % struct.unpack(">II", b[16:24]))' "$1"; }

@test "the report's screens from the real phone-shot are each 780x1688, and the gallery screen shows the output" {
  settled --builders 1
  merged
  run ap report
  assert_success
  assert_output --partial "5 screens of 780x1688"
  local f
  for f in "$D"/report/0[1-5].png; do
    assert_equal "$(size "$f")" 780x1688
    test "$(wc -c < "$f")" -gt 10000
  done
  # the gallery picture is real, and the screen that shows it is larger than a screen of text alone
  test "$(wc -c < "$D/gallery/1.png")" -gt 3000
  test "$(wc -c < "$D/report/02.png")" -gt 10000
}
