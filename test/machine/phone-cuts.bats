#!/usr/bin/env bats
# Where the real phone-shot.sh ends a picture: between text lines and pictures, never through one, and a short page's
# picture is as tall as its content. A real browser, headless (Chromium through node, or Firefox on macOS).
# bats file_tags=feature:phone-pictures,feature:phone-mac-tool
load ../helpers/common
load ../helpers/phone-keep

setup_file() { phone_keep_start; }
teardown_file() { phone_keep_stop; }

setup() {
  W="$(cd "$BATS_TEST_TMPDIR" && pwd -P)"
  SHOT="$REPO/local-tools/common/phone-shot.sh"
  EDGE="$REPO/test/fixtures/phone/edge-rows.py"
  echo '<!doctype html><p>probe</p>' > "$W/probe.html"
  # asked once a file: without a 2x browser each ask is a Firefox start on a new profile (10 s a test in CI's WSL)
  [ ! -e "$BATS_FILE_TMPDIR/no-2x" ] || skip "phone-shot.sh has no 2x browser on this machine"
  "$SHOT" "$W/probe" html "$W/probe.html" 2>/dev/null | grep -q " 780x" || { : > "$BATS_FILE_TMPDIR/no-2x"; skip "phone-shot.sh has no 2x browser on this machine"; }
}

# solid <file> <height px>: a dark picture 780 px wide
solid() {
  python3 -c 'import struct, sys, zlib
w, h = 780, int(sys.argv[2])
chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
raw = (b"\x00" + b"\x20\x30\x60" * w) * h
open(sys.argv[1], "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))' "$1" "$2"
}

@test "a short page's picture is as tall as its content, and the numbers of where it may end are beside it" {
  run cat "$W/probe.cuts.json"
  assert_output --partial '"height":'
  assert_output --partial '"cuts":'
  h="$(python3 "$EDGE" "$W/probe.png" | sed 's/.* 780x\([0-9]*\) .*/\1/')"
  [ "$h" -ge 240 ] && [ "$h" -le 400 ]
}

@test "a long Markdown file's parts end between text lines: the first and last pixel row of each part is blank" {
  python3 -c '
for i in range(70):
    print("## Heading %d\n\nA paragraph of plain words that runs over the edge of a phone screen and so takes more than one line, number %d.\n\n- a bullet\n- another\n" % (i, i))' > "$W/long.md"
  run "$SHOT" "$W/long" md "$W/long.md"
  assert_success
  [ "$(ls "$W"/long-p*.png | wc -l)" -ge 4 ]
  run python3 "$EDGE" "$W"/long-p*.png
  assert_success
  refute_output --partial "=ink"
  # no part over a screen, and none of them a sliver
  while read -r _ size _; do
    [ "${size#780x}" -le 1688 ] && [ "${size#780x}" -ge 800 ] || fail "part of $size"
  done <<<"$output"
}

@test "a Markdown file's pictures of at most a screen are each whole in one part" {
  mkdir "$W/pic"
  solid "$W/pic/a.png" 1500
  { echo "# Run"; for i in 1 2 3 4; do printf '\n## %s of 4: Screen\n\n- Label: value\n- Other: value\n\n![screen](pic/a.png)\n' "$i"; done; } > "$W/shots.md"
  run "$SHOT" "$W/shots" md "$W/shots.md"
  assert_success
  run python3 "$EDGE" "$W"/shots-p*.png
  assert_success
  # a picture cut in two would leave its dark rows at a part's edge
  refute_output --partial "=ink"
  assert_equal "$(python3 -c 'import json, sys; m = json.load(open(sys.argv[1])); print(all(b - a <= 844 for a, b in m["parts"]))' "$W/shots.cuts.json")" True
}

@test "a Markdown file's pictures under a part comment each start a part: every part is one picture, edge to edge" {
  mkdir "$W/scr"
  solid "$W/scr/a.png" 700; solid "$W/scr/b.png" 300; solid "$W/scr/c.png" 320; solid "$W/scr/d.png" 1600
  for f in a b c d; do printf '<!-- part -->\n<!-- %s: Screen\n- Label: value\n-->\n![screen](scr/%s.png)\n\n' "$f" "$f"; done > "$W/screens.md"
  run "$SHOT" "$W/screens" md "$W/screens.md"
  assert_success
  # two short pictures would fit one part; each still gets its own, exactly as tall and as wide as the picture
  assert_equal "$(ls "$W"/screens-p*.png | wc -l | tr -d ' ')" 4
  run python3 "$EDGE" "$W"/screens-p*.png
  assert_success
  assert_output --partial "screens-p1.png 780x700 "
  assert_output --partial "screens-p2.png 780x300 "
  assert_output --partial "screens-p3.png 780x320 "
  assert_output --partial "screens-p4.png 780x1600 "
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a picture taller than the box that hides its overflow adds no height: the page's picture ends under what shows" {
  [ "$(uname -s)" = Linux ] || skip "the Chromium capture is the Linux and WSL tool"
  command -v node >/dev/null || skip "node is not installed"
  d="$BATS_TEST_TMPDIR"
  python3 - "$d/tall.png" <<'PY'
import struct, sys, zlib
w, h = 390, 1200
raw = b"".join(b"\x00" + b"\x40" * w for _ in range(h))
chunk = lambda t, b: struct.pack(">I", len(b)) + t + b + struct.pack(">I", zlib.crc32(t + b))
open(sys.argv[1], "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0))
                              + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
PY
  printf '<!doctype html><body style="margin:0"><p style="margin:0 0 10px">Top</p><div style="height:200px;overflow:hidden"><img src="tall.png" style="display:block;width:100%%"></div><p style="margin:10px 0">More</p>' > "$d/clip.html"
  run "$BATS_TEST_DIRNAME/../../local-tools/common/phone-shot.sh" "$d/clip" html "$d/clip.html"
  assert_success
  run python3 -c 'import json,sys; m=json.load(open(sys.argv[1])); print("tall" if m["height"] > 320 else "fits", len(m["parts"]))' "$d/clip.cuts.json"
  assert_output "fits 1"
}

@test "a coloured box three screens tall with one line of text at its top is three pictures: its painted tail is kept" {
  printf '<!doctype html><meta name="viewport" content="width=device-width"><style>html,body{margin:0}div{height:2300px;background:linear-gradient(#fff,#36c)}</style><div>three screens</div>' > "$W/three.html"
  printf '<!doctype html><meta name="viewport" content="width=device-width"><style>html,body{margin:0}div{height:2300px}</style><div>three screens</div>' > "$W/bare.html"
  run "$SHOT" "$W/three" html "$W/three.html"
  assert_success
  assert_equal "$(printf '%s\n' "$output" | sed 's/.* //' | tr '\n' ' ')" "780x1688 780x1688 780x1224 "
  # the same box with nothing painted in it: the tail holds nothing and is left out
  run "$SHOT" "$W/bare" html "$W/bare.html"
  assert_success
  assert_equal "$(printf '%s\n' "$output" | sed 's/.* //' | tr '\n' ' ')" "780x1688 780x1688 "
}
