#!/usr/bin/env bats
# The page phone-shot.sh builds from a file written as screens (plans/EVAL.md), read through a picture taker that keeps
# the page it is handed; and the files it refuses.

load ../helpers/common
load ../helpers/pyhost

# one Python for the file: every python3 the tests start is a fork of it (test/helpers/pyhost.bash)
# and the tools with their stand-in picture takers, which no test changes, once in the file's folder
setup_file() {
  pyhost_start
  export FW="$BATS_FILE_TMPDIR/fw"
  local W="$FW" c="$BATS_TEST_DIRNAME/../../local-tools/common"
  mkdir -p "$W/cap" "$W/bin"
  # macOS hands the page to phone-bidi.py beside the tool, so the tool is copied there; elsewhere to the node on PATH.
  # Both stand-ins copy it to <out>.html
  export CAP="$c"
  case "$OSTYPE" in darwin*) CAP="$W/cap"; cp "$c/phone-shot.sh" "$c/md2html.py" "$c/md2screens.py" "$CAP/" ;; esac
  printf 'import shutil, sys\nshutil.copy(sys.argv[2][len("file://"):], sys.argv[1] + ".html")\n' > "$W/cap/phone-bidi.py"
  printf '#!/bin/bash\ncp "${3#file://}" "$2.html"\n' > "$W/bin/node"
  chmod +x "$W/bin/node"
  cat > "$FW/EVAL.md" <<'EOF'
# Eval — 2026-12-09 — Notes app saves on every key
Verdict: rerun worker
phone path

**Answer:** The work goes back to the worker, because 1 of 3 criteria failed.

## Fix next
**Answer:** One thing must be fixed first.

1. The note list forgets the last note after a reload, which a reload of the page shows. <!-- R2 -->

## Criteria
**Answer:** 2 of 3 criteria pass, and the note list fails.

- [x] The page saved a note on every key, and its test file passed 4 of 4 tests. <!-- PASS R1; plans/phone/01-page.png 780x1688 -->
- [ ] You said "It lost my note" when you looked at the note list. <!-- FAIL R2;
  plans/phone/02-list.png 780x900 -->
- [x] The command `test/run` ended with PASS 31 tests. <!-- PASS R3 -->

## User said
**Answer:** You said one thing during the eval.

- About the note list, you said "It lost my note".
EOF
  EVAL_MD="$(<"$FW/EVAL.md")"; export EVAL_MD
}
teardown_file() { pyhost_stop; }

# pngs <file> <width> <height>...: white pictures of those sizes, one Python for all
pngs() {
  python3 - "$@" <<'PY'
import struct, sys, zlib
ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
for path, w, h in zip(sys.argv[1::3], map(int, sys.argv[2::3]), map(int, sys.argv[3::3])):
    raw = zlib.compress((b"\0" + b"\xff" * (w * 3)) * h, 1)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + ch(b"IDAT", raw) + ch(b"IEND", b""))
PY
}

setup() {
  W="$BATS_TEST_TMPDIR"
  mkdir -p "$W/plans" "$W/ph"
  printf '%s\n' "$EVAL_MD" > "$W/plans/EVAL.md"
}

# count <text>: how many times $output holds it
count() { local rest; rest=${output//"$1"/}; echo $(( (${#output} - ${#rest}) / ${#1} )); }

# shoot <name> <file>: the page of screens phone-shot.sh hands its picture taker, kept as $W/ph/<name>.html
shoot() { (cd "$W" && PATH="$FW/bin:$PATH" "$CAP/phone-shot.sh" "$W/ph/$1" screens "$2"); }

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "an EVAL.md written as screens is one phone part per screen, each with its banner, title and Answer; what is in comments and the Verdict line is not drawn" {
  run shoot eval plans/EVAL.md
  assert_success
  shows "$W/ph/eval.html"
  [ "$(count '<section data-part')" -eq 4 ] || fail "not 4 screens: $output"
  local k t
  for k in "1|Notes app saves on every key|The work goes back to the worker, because 1 of 3 criteria failed." \
      "2|Fix next|One thing must be fixed first." "3|Criteria|2 of 3 criteria pass, and the note list fails." \
      "4|User said|You said one thing during the eval."; do
    IFS='|' read -r n t a <<<"$k"
    assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - $n of 4</div><h1>$t</h1><p class=\"ans\"><b>Answer:</b> $a</p>"
  done
  # a criterion is drawn with its mark, a numbered line with its number; inline code stays code
  [ "$(count '✓')" -eq 2 ] || fail "not two passed marks"
  [ "$(count '✗')" -eq 1 ] || fail "not one failed mark"
  # nothing between the mark and its text: a space there pushes the first row right of the rows under it
  assert_output --partial '<p class="li"><span class="mk">1.</span>The note list forgets the last note'
  assert_output --partial '<p class="li ok"><span class="mk">✓</span>The page saved a note on every key'
  assert_output --partial 'The command <code>test/run</code> ended with PASS 31 tests.'
  assert_output --partial 'About the note list, you said "It lost my note".'
  for s in 'Verdict' 'phone path' 'R1' 'R2' '780x900' '&lt;!--' '[x]'; do
    refute_output --partial "$s"
  done
  # the same check alone, without a picture
  run python3 "$CAP/md2screens.py" --check "$W/plans/EVAL.md"
  assert_success
  assert_output "screens: 4, each opening with its Answer"
}

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a screen too tall for a phone goes on in a screen of the same title that opens with the same Answer" {
  {
    printf '# Eval — 2026-12-09 — Long criteria\nVerdict: ship\n\n**Answer:** The work can ship, because all 12 criteria pass.\n\n'
    printf '## Criteria\n**Answer:** All 12 criteria pass.\n\n'
    for i in $(seq 1 12); do
      printf -- '- [x] Criterion %s was checked by opening the page, typing a long note, reloading it twice and reading the saved list, which held the note each time. <!-- PASS R%s -->\n' "$i" "$i"
    done
  } > "$W/plans/EVAL.md"
  run shoot long plans/EVAL.md
  assert_success
  shows "$W/ph/long.html"
  local n
  n=$(count '<section data-part')
  [ "$n" -ge 3 ] || fail "12 long criteria fit on $n screens"
  assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - 2 of $n</div><h1>Criteria</h1><p class=\"ans\"><b>Answer:</b> All 12 criteria pass.</p>"
  assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - 3 of $n</div><h1>Criteria (2)</h1><p class=\"ans\"><b>Answer:</b> All 12 criteria pass.</p>"
  [ "$(count '✓')" -eq 12 ] || fail "a criterion was lost or drawn twice"
  assert_output --partial "Criterion 12 was checked"
}

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a file not written as screens gets no picture and one line naming the screen and what is wrong" {
  local good="$W/plans/EVAL.md" bad="$W/plans/BAD.md" i
  local -a edit want
  edit+=('s/^\*\*Answer:\*\* 2 of 3 criteria pass, and the note list fails\.$//')
  want+=('not screens: the "Criteria" screen does not open with **Answer:** and one sentence')
  edit+=('s/^\*\*Answer:\*\* One thing must be fixed first\.$/**Answer:** one thing must be fixed first/')
  want+=('not screens: the "Fix next" screen does not open with **Answer:** and one sentence')
  edit+=('s/^- About the note list.*$/| note list | lost |/')
  want+=('not screens: the "User said" screen has a line that is not a full sentence: "| note list | lost |"')
  edit+=('s/ended with PASS 31 tests\. <!-- PASS R3 -->/ended with PASS 31 tests for R3./')
  want+=('not screens: the "Criteria" screen shows R3 outside a comment')
  edit+=('s/^Verdict: rerun worker$//')
  want+=('not screens: no Verdict: line under the title (other agents read it)')
  for i in "${!edit[@]}"; do
    sed "${edit[$i]}" "$good" > "$bad"
    ! cmp -s "$good" "$bad" || fail "the edit changed nothing: ${edit[$i]}"
    run shoot bad plans/BAD.md
    assert_failure
    assert_output "${want[$i]}"
    [ ! -e "$W/ph/bad.html" ] || fail "a page was made for: ${want[$i]}"
  done
}

# bats test_tags=feature:phone-pictures
@test "where Python writes cp1252 and CRLF by default (Windows), the page is still UTF-8 with LF line ends" {
  run env PYTHONIOENCODING=cp1252 python3 "$CAP/md2screens.py" "$W/plans/EVAL.md"
  assert_success
  assert_output --partial '<span class="mk">✗</span>You said "It lost my note"'
  run env PYTHONIOENCODING=cp1252 python3 "$CAP/md2screens.py" --check "$W/plans/EVAL.md"
  assert_output "screens: 4, each opening with its Answer"
  python3 "$CAP/md2screens.py" "$W/plans/EVAL.md" > "$W/page.html"
  ! grep -q $'\r' "$W/page.html" || fail "the page has CR line ends"
}

# card <name> <args...>: the page phone-shot.sh hands its picture taker for one card, kept as $W/ph/<name>.html
card() { local n="$1"; shift; (cd "$W" && PATH="$FW/bin:$PATH" "$CAP/phone-shot.sh" "$W/ph/$n" card "$@"); }

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a card is a screen in the same look: banner with its place in the set, title, Answer, then the picture; a tall picture goes on in cards with the same banner" {
  pngs "$W/shot.png" 780 600 "$W/some.png" 780 1500 "$W/tall.png" 780 4000
  run card one "Eval 2026-12-17" "The settings page" "The page shows its heading." png "$W/shot.png" 2/5
  assert_success
  shows "$W/ph/one.html"
  [ "$(count '<section data-part')" -eq 1 ] || fail "not one card: $output"
  assert_output --partial '<div class="bar">Eval 2026-12-17 - 2 of 5</div><h1>The settings page</h1><p class="ans"><b>Answer:</b> The page shows its heading.</p><div class="win" style="height:300px">'
  assert_output --partial "shot.png\" style=\"width:390px;height:300px\">"
  # no picture: the Answer alone, numbered within the call
  run card none "Eval 2026-12-17" "The chart" "The chart could not be drawn, because the page gave an error."
  assert_success
  shows "$W/ph/none.html"
  assert_output --partial '<div class="bar">Eval 2026-12-17 - 1 of 1</div><h1>The chart</h1><p class="ans"><b>Answer:</b> The chart could not be drawn, because the page gave an error.</p></section>'
  # a picture a little taller than the room is drawn smaller, whole; a much taller one is cut into cards of one banner
  run card some "Eval" "A page" "It is whole." png "$W/some.png"
  assert_success
  [ "$(grep -o '<section data-part' "$W/ph/some.html" | wc -l)" -eq 1 ] || fail "a 750 px tall picture was cut"
  run card tall "Eval" "A long page" "It goes on." png "$W/tall.png" 3/4
  assert_success
  shows "$W/ph/tall.html"
  local n; n=$(count '<section data-part')
  [ "$n" -ge 3 ] || fail "a 2000 px tall picture fits on $n cards"
  [ "$(count '<div class="bar">Eval - 3 of 4</div>')" -eq "$n" ] || fail "a card lost the banner"
  assert_output --partial '<h1>A long page (2)</h1><p class="ans"><b>Answer:</b> It goes on.</p>'
  # every window is at most the room under the Answer: no card is taller than a phone screen
  local hs; hs="$(grep -o 'class="win" style="height:[0-9.]*' <<<"$output" | sed 's/.*://')"
  [ -n "$hs" ] || fail "no window in the page"
  # shellcheck disable=SC2086
  python3 -c "import sys; sys.exit(1 if [print('a window', h, 'px tall') for h in sys.argv[1:] if float(h) > 700] else 0)" $hs
}

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "a card that cannot be drawn gets no picture and one line saying why" {
  local -a want
  run card bad "Eval" "T" "not a sentence"
  assert_failure; assert_output 'not a card: the Answer is not one full sentence: "not a sentence"'
  run card bad "Eval" "T" "It works." png "$W/none.png"
  assert_failure; assert_output "not a card: no picture file $W/none.png"
  run card bad "Eval" "T" "It works." 9/5
  assert_failure; assert_output 'not a card: the place in the set is "9/5", not K/N as in 2/5'
  run card bad "Eval" "Check c2" "It works."
  assert_failure; assert_output 'not a card: the card shows c2, an id the reader cannot know'
  run card bad "Eval" "T" "It works." gif "$W/x"
  [ "$status" -eq 2 ] || fail "exit $status"; assert_output "phone-shot.sh: unknown card content 'gif' (png|html|md|tmux)"
  [ ! -e "$W/ph/bad.html" ] || fail "a page was made"
}

# bats test_tags=feature:phone-pictures
@test "a set page holds the named pictures in order under a title no other window has, and a missing picture is refused" {
  local w="$BATS_TEST_TMPDIR" page title
  mkdir -p "$w/ph"; : > "$w/ph/01-a.png"; : > "$w/ph/02-b.png"
  run "$REPO/local-tools/common/phone-shot.sh" "$w/ph/set" set "Eval 2026-12-17" "$w/ph/01-a.png" "$w/ph/02-b.png"
  assert_success
  grep -Eqx "page: $w/ph/set\.html\|Eval 2026-12-17 cs-[a-z0-9]{6}" <<<"$output" || fail "no page line: $output"
  page="${output#page: }"; title="${page#*|}"
  grep -qF "<title>$title</title>" "$w/ph/set.html"
  # in order, and by a path relative to the page: a browser on another system cannot follow this one's absolute paths
  grep -q 'src="01-a.png".*src="02-b.png"' "$w/ph/set.html"
  run "$REPO/local-tools/common/phone-shot.sh" "$w/ph/set" set "Eval" "$w/ph/none.png"
  assert_failure 1
  assert_output "not a set: no picture file $w/ph/none.png"
}
