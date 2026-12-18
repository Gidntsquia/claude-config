#!/usr/bin/env bats
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# The run report taken with the real phone-shot.sh (a real browser, headless): every screen is at most one phone screen.
load ../helpers/common
load ../helpers/autopilot
load ../helpers/phone-keep

setup_file() { phone_keep_start; }
teardown_file() { phone_keep_stop; }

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
  assert_output --partial "7 screens, each 780 px wide"
  local f h
  for f in "$D"/report/0[1-7].png; do
    assert_equal "$(size "$f" | cut -dx -f1)" 780
    h="$(size "$f" | cut -dx -f2)"
    [ "$h" -le 1688 ] || fail "$f is $h px tall"
    test "$(wc -c < "$f")" -gt 10000
  done
  # a screen of a few lines is not padded to a full screen; the output screen is nearly full
  [ "$(size "$D/report/01.png" | cut -dx -f2)" -lt 1000 ]
  [ "$(size "$D/report/02.png" | cut -dx -f2)" -gt 1400 ]
  # the output's picture ends at one of the places the capture tool measured, and the sentence on the rest follows it
  run python3 -c 'import json, re, sys
cuts = json.load(open(sys.argv[1]))["cuts"]
h = float(re.search(r"class=\"pic\" style=\"height:([0-9.]+)px", open(sys.argv[2]).read()).group(1))
print(h in cuts, h > 400)' "$D/gallery/1.cuts.json" "$D/report/02.html"
  assert_output "True True"
  grep -q "<p>The output goes on below this screen; gallery item 1 has all of it.</p>" "$D/report/02.html"
  # the last pixel row of the output screen is blank: nothing is sliced at its foot
  run python3 "$REPO/test/fixtures/phone/edge-rows.py" "$D/report/02.png"
  assert_output --partial "bottom=blank"
}

@test "a two-phase run's report from the real phone-shot has a Directions tried screen per phase, and every screen opens with Answer:" {
  # phase 1 needs a second round (a failed check and a note), so one phase shows a restart
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note"
  PHASES=2 settled --builders 2
  built
  ap round
  again
  ap judge
  until_status 'next: phase'
  ap phase
  again
  ap judge
  until_status 'next: phase'
  ap phase
  until_status 'next: gallery'
  ap gallery
  until_status 'next: report'
  run ap report
  assert_success
  run grep -c '^<!-- [0-9]* of [0-9]*: Directions tried, phase [12]$' "$D/REPORT.md"
  assert_output 2
  plain_report "$D/REPORT.md"
  # the acceptance check as the plan words it: with the comments taken out, no builder, checker or criterion id is left
  run python3 -c 'import re, sys; t = re.sub(r"(?s)<!--.*?-->", "", open(sys.argv[1]).read()); print(len(re.findall(r"\b[bkc][0-9]+\b", t)), t.count("![screen "))' "$D/REPORT.md"
  assert_output --regexp '^0 [0-9]+$'
  local f n=0
  for f in "$D"/report/[0-9][0-9].html; do
    # the Answer line is the first thing under the title
    python3 -c 'import re, sys; t = open(sys.argv[1]).read(); sys.exit(0 if re.search(r"</h1>\n<p class=\"ans\"><b>Answer:</b> [^<]+[.!?]</p>", t) else 1)' "$f" || fail "no Answer under the title in $f"
    assert_equal "$(size "${f%.html}.png" | cut -dx -f1)" 780
    [ "$(size "${f%.html}.png" | cut -dx -f2)" -le 1688 ] || fail "${f%.html}.png is taller than a screen"
    n=$((n + 1))
  done
  assert_equal "$n" "$(grep -c '^!\[screen ' "$D/REPORT.md")"
  # kept for a look when asked: the pictures and REPORT.md
  if [ -n "${AUTOPILOT_KEEP_REPORT:-}" ]; then mkdir -p "$AUTOPILOT_KEEP_REPORT" && cp -r "$D/report" "$D/REPORT.md" "$D/directions" "$AUTOPILOT_KEEP_REPORT/"; fi
}
