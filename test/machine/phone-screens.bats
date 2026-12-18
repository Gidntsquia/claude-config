#!/usr/bin/env bats
# not on Windows: phone-shot.sh takes its pictures with Playwright or the Mac's Firefox, which the Windows runner lacks
# An EVAL.md written as screens, pictured by the real phone-shot.sh (a real browser, headless): one picture per screen.

load ../helpers/common
load ../helpers/phone-keep

setup_file() { phone_keep_start; }
teardown_file() { phone_keep_stop; }

setup() {
  case "$(uname -s)" in MINGW*|MSYS*|CYGWIN*) skip "phone-shot.sh takes its pictures with Playwright or the Mac's Firefox, which the Windows runner lacks";; esac
  temp_home
  W="$TEST_HOME/w"; mkdir -p "$W/plans" "$W/ph"
  # the real tool finds its browser (node and Playwright, or Firefox) under the real home; it writes only under $W
  export HOME="$REAL_HOME" TMPDIR="$W"
  echo '<!doctype html><p>probe</p>' > "$W/probe.html"
  # asked once a file: without a 2x browser each ask is a Firefox start on a new profile (10 s a test in CI's WSL)
  [ ! -e "$BATS_FILE_TMPDIR/no-2x" ] || skip "phone-shot.sh has no 2x browser on this machine"
  "$REPO/local-tools/common/phone-shot.sh" "$W/probe" html "$W/probe.html" 2>/dev/null | grep -q " 780x[0-9]*$" || { : > "$BATS_FILE_TMPDIR/no-2x"; skip "phone-shot.sh has no 2x browser on this machine"; }
}

# the colour of a picture's pixel at (x, y), as #rrggbb (PNG, 8-bit RGB or RGBA, read with the standard library)
pixel() {
  python3 - "$@" <<'PY'
import struct, sys, zlib
path, x, y = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
b, i, idat = open(path, "rb").read(), 8, b""
while i < len(b):
    n, t = struct.unpack(">I4s", b[i:i + 8]); d = b[i + 8:i + 8 + n]; i += 12 + n
    if t == b"IHDR": w, h, depth, ct = struct.unpack(">IIBB", d[:10])
    elif t == b"IDAT": idat += d
bpp = {2: 3, 6: 4}[ct]
raw, stride, prev = zlib.decompress(idat), w * bpp, bytearray(w * bpp)
for r in range(y + 1):
    f, row = raw[r * (stride + 1)], bytearray(raw[r * (stride + 1) + 1:(r + 1) * (stride + 1)])
    for k in range(stride):
        a = row[k - bpp] if k >= bpp else 0
        c = prev[k - bpp] if k >= bpp else 0
        p = a + prev[k] - c
        pred = [0, a, prev[k], (a + prev[k]) // 2,
                a if abs(p - a) <= abs(p - prev[k]) and abs(p - a) <= abs(p - c) else prev[k] if abs(p - prev[k]) <= abs(p - c) else c][f]
        row[k] = (row[k] + pred) & 255
    prev = row
print("#%02x%02x%02x" % tuple(prev[x * bpp:x * bpp + 3]))
PY
}

# pane_says <session> <text>: the tmux pane shows that text.
pane_says() { tmux capture-pane -p -t "$1" | grep -qF -- "$2"; }

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "an EVAL.md written as screens becomes one phone picture per screen, each opening with its banner and none taller than a phone screen" {
  {
    printf '# Eval — 2026-12-09 — Notes app saves on every key\nVerdict: rerun worker\nphone path\n\n'
    printf '**Answer:** The work goes back to the worker, because 1 of 9 criteria failed.\n\n'
    printf '## Fix next\n**Answer:** One thing must be fixed first.\n\n'
    printf '1. The note list forgets the last note after a reload, which a reload of the page shows. <!-- R2 -->\n\n'
    printf '## Criteria\n**Answer:** 8 of 9 criteria pass, and the note list fails.\n\n'
    for i in 1 2 3 4 5 6 7 8 9; do
      printf -- '- [x] Criterion %s was checked by opening the page, typing a long note, reloading it twice and reading the saved list, which held the note each time. <!-- PASS R%s; plans/phone/0%s-page.png 780x1688 -->\n' "$i" "$i" "$i"
    done
    printf '\n## User said\n**Answer:** You said one thing during the eval.\n\n- About the note list, you said "It lost my note".\n'
  } > "$W/plans/EVAL.md"
  run python3 "$REPO/local-tools/common/md2screens.py" --check "$W/plans/EVAL.md"
  assert_success
  local n="${output#screens: }"; n="${n%%,*}"
  [ "$n" -ge 5 ] || fail "nine long criteria fit on one screen: $output"
  run "$REPO/local-tools/common/phone-shot.sh" "$W/ph/eval" screens "$W/plans/EVAL.md"
  assert_success
  [ "$(grep -c '^png ' <<<"$output")" -eq "$n" ] || fail "$n screens gave other than $n pictures: $output"
  local k f wh
  for k in $(seq 1 "$n"); do
    f="$W/ph/eval-p$k.png"
    grep -qx "png $f [0-9]*x[0-9]*" <<<"$output" || fail "no picture $f"
    wh="$(grep -x "png $f [0-9]*x[0-9]*" <<<"$output")"; wh="${wh##* }"
    [ "${wh%x*}" = 780 ] || fail "$f is $wh, not 780 wide"
    [ "${wh#*x}" -le 1688 ] || fail "$f is $wh, taller than a phone screen"
    # the banner's dark blue at the top of every picture: each picture starts where its screen starts
    assert_equal "$(pixel "$f" 40 6)" "#1f3a5f"
  done
}

# bats test_tags=feature:phone-pictures,feature:phone-mac-tool
@test "a card of a markdown table and a card of a tmux pane each open with the banner and are no taller than a phone screen; a long table goes on in further cards" {
  command -v tmux >/dev/null || skip "no tmux"
  local s="ev-card-$$-$RANDOM" i f wh
  printf '| Check | Time (seconds) | Result |\n|---|---|---|\n| Unit tests | 12 | 31 of 31 passed |\n' > "$W/t.md"
  { printf '| Name | Time (seconds) | Result |\n|---|---|---|\n'; for i in $(seq 1 70); do printf '| Row %s | %s | passed with a long remark that wraps |\n' "$i" "$i"; done; } > "$W/long.md"
  run "$REPO/local-tools/common/phone-shot.sh" "$W/ph/t" card "Eval 2026-12-17" "Check times" "All checks passed in 12 seconds." md "$W/t.md" 2/5
  assert_success
  grep -Eqx "png $W/ph/t.png 780x[0-9]+" <<<"$output" || fail "no 780 wide picture: $output"
  assert_equal "$(pixel "$W/ph/t.png" 40 6)" "#1f3a5f"
  tmux new-session -d -s "$s" -x 50 -y 12 "printf 'card pane\n'; cat"
  wait_until 5 pane_says "$s" 'card pane'
  run "$REPO/local-tools/common/phone-shot.sh" "$W/ph/term" card "Eval 2026-12-17" "The pane" "The pane printed its line." tmux "$s"
  tmux kill-session -t "$s" 2>/dev/null || true
  assert_success
  assert_equal "$(pixel "$W/ph/term.png" 40 6)" "#1f3a5f"
  # the pane's dark background is under the Answer
  local th; th="$(grep -o '[0-9]*$' <<<"$output")"
  local y dark=""
  for y in $(seq 300 8 $((th - 1))); do [ "$(pixel "$W/ph/term.png" 400 "$y")" = "#111111" ] && { dark=$y; break; }; done
  [ -n "$dark" ] || fail "no dark terminal row under the Answer in a picture $th tall"
  run "$REPO/local-tools/common/phone-shot.sh" "$W/ph/long" card "Eval 2026-12-17" "A long table" "All 70 rows passed." md "$W/long.md"
  assert_success
  local n; n="$(grep -c '^png ' <<<"$output")"
  [ "$n" -ge 2 ] || fail "70 rows on $n card(s): $output"
  for i in $(seq 1 "$n"); do
    f="$W/ph/long-p$i.png"
    wh="$(grep "^png $f " <<<"$output")"; wh="${wh##* }"
    [ "${wh%x*}" = 780 ] && [ "${wh#*x}" -le 1688 ] || fail "$f is $wh"
    assert_equal "$(pixel "$f" 40 6)" "#1f3a5f"
  done
}
