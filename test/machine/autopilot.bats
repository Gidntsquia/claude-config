#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The run report taken with the real phone-shot.sh (a real browser, headless): every screen is at most one phone screen.
load ../helpers/common
load ../helpers/autopilot

setup() {
  ap_setup
  export AUTOPILOT_PHONE_SHOT="$REPO/local-tools/common/phone-shot.sh"
  # the real tool finds its browser (node and Playwright, or Firefox) under the real home; autopilot itself writes
  # only under AUTOPILOT_HOME and the scratch project
  export HOME="$REAL_HOME"
  echo '<!doctype html><p>probe</p>' > "$T/probe.html"
  "$AUTOPILOT_PHONE_SHOT" "$T/probe" html "$T/probe.html" 2>/dev/null | grep -q " 780x[0-9]*$" || skip "phone-shot.sh has no 2x browser on this machine"
}
teardown() { ap_teardown; }

size() { python3 -c 'import struct,sys; b=open(sys.argv[1],"rb").read(24); print("%dx%d" % struct.unpack(">II", b[16:24]))' "$1"; }

@test "the report's screens from the real phone-shot are 780 wide and as tall as their lines, and the output screen ends on a measured line" {
  settled --builders 1
  # an output of 200 numbered lines: far taller than the room under its screen's title and input
  python3 -c 'import json, sys; p = sys.argv[1]; d = json.load(open(p)); d["gallery"][0].update(run="seq 1 200 > long.txt", screen="text long.txt"); json.dump(d, open(p, "w"))' "$D/criteria.json"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  finished
  run ap report
  assert_success
  assert_output --partial "5 screens, each 780 px wide"
  local f h
  for f in "$D"/report/0[1-5].png; do
    assert_equal "$(size "$f" | cut -dx -f1)" 780
    h="$(size "$f" | cut -dx -f2)"
    [ "$h" -le 1688 ] || fail "$f is $h px tall"
    test "$(wc -c < "$f")" -gt 10000
  done
  # a screen of a few lines is not padded to a full screen; the output screen is nearly full
  [ "$(size "$D/report/01.png" | cut -dx -f2)" -lt 1000 ]
  [ "$(size "$D/report/02.png" | cut -dx -f2)" -gt 1400 ]
  # the output's picture ends at one of the places the capture tool measured, and the More line follows it
  run python3 -c 'import json, re, sys
cuts = json.load(open(sys.argv[1]))["cuts"]
h = float(re.search(r"class=\"pic\" style=\"height:([0-9.]+)px", open(sys.argv[2]).read()).group(1))
print(h in cuts, h > 400)' "$D/gallery/1.cuts.json" "$D/report/02.html"
  assert_output "True True"
  grep -q "<p>More: gallery item 1</p>" "$D/report/02.html"
  # the last pixel row of the output screen is blank: nothing is sliced at its foot
  run python3 "$REPO/test/fixtures/phone/edge-rows.py" "$D/report/02.png"
  assert_output --partial "bottom=blank"
}
