#!/usr/bin/env bats
# The page phone-shot.sh builds from a file written as screens (plans/EVAL.md), read through a picture taker that keeps
# the page it is handed; and the files it refuses.

load ../helpers/common

setup() {
  W="$(mktemp -d)"
  mkdir -p "$W/cap" "$W/bin" "$W/plans" "$W/ph"
  local c="$BATS_TEST_DIRNAME/../../local-tools/common"
  cp "$c/phone-shot.sh" "$c/md2html.py" "$c/md2screens.py" "$W/cap/"
  # macOS hands the page to phone-bidi.py, elsewhere to node: both stand-ins copy it to <out>.html
  printf 'import shutil, sys\nshutil.copy(sys.argv[2][len("file://"):], sys.argv[1] + ".html")\n' > "$W/cap/phone-bidi.py"
  printf '#!/bin/bash\ncp "${3#file://}" "$2.html"\n' > "$W/bin/node"
  chmod +x "$W/bin/node"
  cat > "$W/plans/EVAL.md" <<'EOF'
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
}

teardown() { rm -rf "$W"; }

# shoot <name> <file>: the page of screens phone-shot.sh hands its picture taker, kept as $W/ph/<name>.html
shoot() { (cd "$W" && PATH="$W/bin:$PATH" "$W/cap/phone-shot.sh" "$W/ph/$1" screens "$2"); }

# bats test_tags=feature:phone-pictures,standin:phone-bidi
@test "an EVAL.md written as screens is one phone part per screen, each with its banner, title and Answer; what is in comments and the Verdict line is not drawn" {
  run shoot eval plans/EVAL.md
  assert_success
  run cat "$W/ph/eval.html"
  [ "$(grep -o '<section data-part' <<<"$output" | wc -l)" -eq 4 ] || fail "not 4 screens: $output"
  local k t
  for k in "1|Notes app saves on every key|The work goes back to the worker, because 1 of 3 criteria failed." \
      "2|Fix next|One thing must be fixed first." "3|Criteria|2 of 3 criteria pass, and the note list fails." \
      "4|User said|You said one thing during the eval."; do
    IFS='|' read -r n t a <<<"$k"
    assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - $n of 4</div><h1>$t</h1><p class=\"ans\"><b>Answer:</b> $a</p>"
  done
  # a criterion is drawn with its mark, a numbered line with its number; inline code stays code
  [ "$(grep -o '✓' <<<"$output" | wc -l)" -eq 2 ] || fail "not two passed marks"
  [ "$(grep -o '✗' <<<"$output" | wc -l)" -eq 1 ] || fail "not one failed mark"
  # nothing between the mark and its text: a space there pushes the first row right of the rows under it
  assert_output --partial '<p class="li"><span class="mk">1.</span>The note list forgets the last note'
  assert_output --partial '<p class="li ok"><span class="mk">✓</span>The page saved a note on every key'
  assert_output --partial 'The command <code>test/run</code> ended with PASS 31 tests.'
  assert_output --partial 'About the note list, you said "It lost my note".'
  for s in 'Verdict' 'phone path' 'R1' 'R2' '780x900' '&lt;!--' '[x]'; do
    refute_output --partial "$s"
  done
  # the same check alone, without a picture
  run python3 "$W/cap/md2screens.py" --check "$W/plans/EVAL.md"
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
  run cat "$W/ph/long.html"
  local n
  n=$(( $(grep -o '<section data-part' <<<"$output" | wc -l) ))   # BSD wc pads its number
  [ "$n" -ge 3 ] || fail "12 long criteria fit on $n screens"
  assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - 2 of $n</div><h1>Criteria</h1><p class=\"ans\"><b>Answer:</b> All 12 criteria pass.</p>"
  assert_output --partial "<div class=\"bar\">Eval 2026-12-09 - 3 of $n</div><h1>Criteria (2)</h1><p class=\"ans\"><b>Answer:</b> All 12 criteria pass.</p>"
  [ "$(grep -o '✓' <<<"$output" | wc -l)" -eq 12 ] || fail "a criterion was lost or drawn twice"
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
  run env PYTHONIOENCODING=cp1252 python3 "$W/cap/md2screens.py" "$W/plans/EVAL.md"
  assert_success
  assert_output --partial '<span class="mk">✗</span>You said "It lost my note"'
  run env PYTHONIOENCODING=cp1252 python3 "$W/cap/md2screens.py" --check "$W/plans/EVAL.md"
  assert_output "screens: 4, each opening with its Answer"
  python3 "$W/cap/md2screens.py" "$W/plans/EVAL.md" > "$W/page.html"
  ! grep -q $'\r' "$W/page.html" || fail "the page has CR line ends"
}
