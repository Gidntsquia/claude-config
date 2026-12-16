#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# A person's judgements in the judged loop (skills/judge-loop/scripts/judge-loop.py): the plan's `Rejected:` and
# `Accepted:` lines become anchors and their words reach every judge's first turn. Two projects are run once for
# the file (setup_file) with the stand-in claude; each test reads what their steps printed and what it was sent.
load ../helpers/common
load ../helpers/judge-loop

# keep_logs <name>: what the stand-in was started with and sent since the last call, as $FAKE_CTL/<name>-*.
keep_logs() {
  local f
  for f in argv.log msgs.jsonl; do
    if [ -f "$FAKE_CTL/$f" ]; then mv "$FAKE_CTL/$f" "$FAKE_CTL/$1-$f"; else : > "$FAKE_CTL/$1-$f"; fi
  done
}

# person_plan <references or ""> <person line>...: a judge-mode plan with those lines in its section.
person_plan() {
  local refs="$1"
  shift
  {
    printf '# Spec: a scratch thing\n\n## Judged loop\nMode: judge\n'
    printf 'Wanted: a calm picture of a heron standing in shallow water\n'
    printf 'Capture: `cp art.txt "$LOOP_OUT/art.txt"`\nGuard: `test ! -e broken`\nTime limit: 2h\n'
    if [ -n "$refs" ]; then printf 'References: %s\n' "$refs"; fi
    printf '%s\n' "$@"
    printf '\n## Acceptance criteria\n- [ ] it passes\n'
  } > plans/PLAN.md
}

setup_file() {
  jl_file_setup
  # "proj": a rejected file and a reference the person accepted
  person_plan ref.txt 'Rejected: old/first.txt | too busy, the heron is lost in the reeds' \
    '- `Accepted:` `ref.txt` | This is it'
  mkdir -p old
  echo "MAJORS=1 FIRSTFILE" > old/first.txt
  echo "REFFILE a note" > ref.txt
  echo "MAJORS=0" > art.txt
  jl_commit start
  jl_step check "$JL" check
  keep_logs check
  ls plans/loop/anchors > "$JL_OUT/anchors"
  cp plans/loop/checked.json "$JL_OUT/checked.json"
  jl_step baseline "$JL" baseline
  keep_logs baseline
  jl_step status "$JL" status
  # a person line changed after the clean check
  sed -i.bak 's/too busy, the heron/far too busy, the heron/' plans/PLAN.md
  jl_step edited-cand "$JL" cand 1 "a fault" "a change"
  jl_step edited-round "$JL" round
  keep_logs edited

  # "miss": a path that is not there, an accepted folder alone, then a rejected item every judge passes
  jl_project miss
  person_plan "" 'Rejected: nothere.txt | I threw this out'
  echo "MAJORS=1" > art.txt
  jl_commit start
  jl_step gone "$JL" check
  keep_logs gone
  person_plan "" 'Accepted: pilot | I liked this one'
  mkdir pilot
  echo "MAJORS=0 PILOTFILE" > pilot/a.txt
  jl_step accepted-only "$JL" check
  ls plans/loop/anchors > "$JL_OUT/accepted-anchors"
  cat plans/loop/anchors/ref-person-1/a.txt > "$JL_OUT/accepted-file"
  keep_logs accepted
  person_plan "" 'Rejected: bad.txt | I threw this out'
  echo "MAJORS=0" > bad.txt
  jl_step missed "$JL" check
  ls plans/loop/anchors > "$JL_OUT/miss-anchors"
  if [ -e plans/loop/checked.json ]; then echo yes > "$JL_OUT/missed-checked"; fi
}

setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "the loop starts shell commands and headless sessions the Unix way" ;;
  esac
  cd "$T/proj" || return 1
}

@test "check copies a Rejected or Accepted path that is no reference into the anchors, numbered by line" {
  jl_saw check
  assert_success
  assert_equal "${#lines[@]}" 1
  assert_output --partial "check: clean, every judge failed 1 wrong anchor"
  # line 2 names a reference: it stays a reference and is no anchor
  assert_equal "$(cat "$JL_OUT/anchors")" wrong-person-1.txt
  # an accepted folder is copied as a folder; alone it is no wrong anchor, so no judge starts
  assert_equal "$(cat "$JL_OUT/accepted-anchors")" ref-person-1
  assert_equal "$(cat "$JL_OUT/accepted-file")" "MAJORS=0 PILOTFILE"
  jl_saw accepted-only
  assert_failure
  assert_output --partial "no wrong-* anchor"
  assert_equal "$(wc -l < "$FAKE_CTL/accepted-argv.log" | tr -d ' ')" 0
  # the copy of a line that is gone from the plan is taken away at the next check
  assert_equal "$(cat "$JL_OUT/miss-anchors")" wrong-person-1.txt
}

@test "a Rejected item that a judge passes makes check print missed with its anchor's name" {
  cd "$T/miss"
  jl_saw missed
  assert_failure
  assert_equal "${#lines[@]}" 1
  assert_output --partial "check: missed:"
  assert_output --partial "wrong-person-1 passed by judge 1, 2, 3"
  assert_file_not_exist "$JL_OUT/missed-checked"
}

@test "a Rejected or Accepted path that is not there makes check print missing, exit 2 and start no judge" {
  jl_saw gone
  assert_equal "$status" 2
  assert_output "check: missing: nothere.txt"
  assert_equal "$(wc -l < "$FAKE_CTL/gone-argv.log" | tr -d ' ')" 0
}

@test "after the references a judge's first turn lists every item: its label, its files and the person's words" {
  run python3 - "$FAKE_CTL/baseline-msgs.jsonl" <<'PY'
import json, sys
msgs = [json.loads(l) for l in open(sys.argv[1])]
bad = []
if len(msgs) != 4:
    bad.append(f"{len(msgs)} messages, not 3 judges and a second pass")
for m in msgs:
    t = m["text"]
    for want in ('"too busy, the heron is lost in the reeds"', '"This is it"', "FIRSTFILE",
                 "Rejected example 1", "Accepted example 2", "rejected example 1: first.txt"):
        if want not in t:
            bad.append(f"missing {want!r}")
    if "REFFILE" not in t or t.find("REFFILE") > t.find("Rejected example 1"):
        bad.append("the items do not come after the references")
    if "Accepted example 2" in t and "reference 1" not in t.split("Accepted example 2")[1].split("Piece 1")[0].split("A piece of")[0]:
        bad.append("the accepted reference is not named by its reference label")
    if t.count("REFFILE") != 1:
        bad.append("the reference's file is sent twice")
    if not t.find("Accepted example 2") < t.find("MAJORS=0"):
        bad.append("the items do not come before the work")
print("\n".join(sorted(set(bad))) or "ok")
PY
  assert_output ok
}

@test "when a person's anchor is the set being judged, its own item is left out of the first turn" {
  run python3 - "$FAKE_CTL/check-msgs.jsonl" <<'PY'
import json, sys
msgs = [json.loads(l) for l in open(sys.argv[1])]
first = [m["text"] for m in msgs if "a calm picture of a heron" in m["text"]]
bad = []
# the one anchor, judged by 3 judges and a second pass
if len(first) != 4:
    bad.append(f"{len(first)} first turns, not 4")
for t in first:
    # the file is there once, as the piece being judged
    if t.count("FIRSTFILE") != 1:
        bad.append("the anchor's file is in the turn that judges it twice, or missing")
    if "too busy" in t or "Rejected example 1" in t or "rejected example 1" in t:
        bad.append("the anchor's turn holds its own item")
    if '"This is it"' not in t or "Accepted example 2" not in t:
        bad.append("the other item is missing")
print("\n".join(sorted(set(bad))) or "ok")
PY
  assert_output ok
}

@test "a Rejected line edited after the clean check makes cand and round refuse until check runs again" {
  grep -qE '"person": "[0-9a-f]{16}"' "$JL_OUT/checked.json"
  jl_saw edited-cand
  assert_failure
  assert_output --partial "run check"
  jl_saw edited-round
  assert_failure
  assert_output --partial "Rejected: and Accepted: lines changed"
  assert_output --partial "run check"
  assert_equal "$(wc -l < "$FAKE_CTL/edited-argv.log" | tr -d ' ')" 0
}

@test "status ends with the count of the person's anchors" {
  jl_saw status
  assert_success
  assert_output --regexp '; person anchors: 1 rejected, 0 accepted$'
}

@test "the skill and both prompt templates name the person's lines, and the script's own text equals the templates'" {
  local f="$REPO/skills/judge-loop/SKILL.md" c
  for c in 'Rejected:' 'Accepted:' 'wrong-person-' 'ref-person-' 'check: missing:' "the user's anchors" \
           'person anchors' 'a change to one comes from the user, through the plan'; do
    grep -qF -- "$c" "$f" || fail "SKILL.md does not name $c"
  done
  run grep -nE 'Never write|own anchors' "$f"
  assert_failure
  grep -qx '=== PERSON' "$REPO/skills/judge-loop/prompts/judge.txt"
  grep -qx '=== PERSON' "$REPO/skills/judge-loop/prompts/filter.txt"
  grep -qF 'Report a difference where the work itself shows it, because' "$REPO/skills/judge-loop/prompts/judge.txt"
  grep -qF 'Confirm a claim where the work itself shows what the claim says, because' \
    "$REPO/skills/judge-loop/prompts/filter.txt"
  grep -qF "a fault the owner's words name in it is a difference when the work shows that fault" \
    "$REPO/skills/judge-loop/prompts/judge.txt"
  # the text the script falls back on is each template's `=== PERSON` section, word for word
  run python3 - "$REPO/skills/judge-loop" <<'PY'
import importlib.util, os, re, sys
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("jl", os.path.join(root, "scripts", "judge-loop.py"))
jl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(jl)
bad = []
for kind in ("judge", "filter"):
    text = open(os.path.join(root, "prompts", kind + ".txt"), encoding="utf-8").read()
    own = re.search(r"^=== PERSON\n(.*?)\n\n=== ", text, re.S | re.M).group(1)
    if not isinstance(jl.PERSON_TEXT, dict) or jl.PERSON_TEXT.get(kind) != own:
        bad.append(kind)
print(" ".join(bad) or "ok")
PY
  assert_output ok
}

@test "the pilot skill plans a pilot first unless the user says otherwise, carries the user's words and labels every reference" {
  local f="$REPO/skills/judge-loop-pilot/SKILL.md" c
  for c in 'plans/pilot/' 'User said' 'a judged loop follows the eval' '"This is it"' '"Not this"' '"Unsure"' \
           'Accepted: <path> | This is it' 'Rejected: <path> | <words>' 'Accepted: <path> | <words>' \
           'Skip the pilot' 'what is wrong' '/.claude/skills/judge-loop-setup/SKILL.md'; do
    grep -qF -- "$c" "$f" || fail "judge-loop-pilot/SKILL.md does not hold $c"
  done
  # steps 1 to 3 for the replan, and the user's words are never a "verdict"
  for c in '1. ' '2. ' '3. '; do
    grep -qE "^$c" "$f" || fail "the pilot skill has no step $c"
  done
  run grep -nE 'verdict|reference picture|pictures a round' "$f"
  assert_failure
}
