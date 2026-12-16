#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# A person's judgements in the judged loop, as the texts name them: the skill, the two prompt templates, the script's
# own fallback text and the planner's pilot skill. The loop itself run on `Rejected:` and `Accepted:` lines is in
# test/machine/judge-loop-person.bats.
load ../helpers/common

setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "the loop starts shell commands and headless sessions the Unix way" ;;
  esac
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
