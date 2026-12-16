#!/usr/bin/env bats
# not on Windows: the loop starts shell commands and headless sessions the Unix way
# bats file_tags=feature:judge-loop
# The judge-loop script (skills/judge-loop/scripts/judge-loop.py) in judge mode, with a stand-in claude
# (test/fixtures/judge-loop/claude) whose replies are set by tokens in the judged file: the judges' command line,
# the score, the check on the anchors and the frozen prompts. Two projects are run once for the file
# (setup_file); each test reads what their steps printed and what the stand-in was sent.
# The two scenarios cost 2 s of stand-in sessions before the first test, so the file is in the machine tier.
load ../helpers/common
load ../helpers/judge-loop

# keep_logs <name>: what the stand-in was started with and sent since the last call, as $FAKE_CTL/<name>-*.
keep_logs() {
  local f
  for f in argv.log msgs.jsonl; do
    if [ -f "$FAKE_CTL/$f" ]; then mv "$FAKE_CTL/$f" "$FAKE_CTL/$1-$f"; else : > "$FAKE_CTL/$1-$f"; fi
  done
}

setup_file() {
  jl_file_setup
  # "proj": one reference picture (1x1 PNG); the first attempt has 3 majors a judge, 1 of them rejected, and 2 minors
  jl_judge_plan 2h ref.png
  python3 - <<'PY'
import base64
open("ref.png", "wb").write(base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="))
PY
  echo "MAJORS=3 REJECT=1 MINORS=2" > art.txt
  jl_commit start
  # every judge's first reply on the wrong anchor is unreadable
  jl_anchor wrong-damaged "MAJORS=2 GARBLE"
  cp ref.png plans/loop/anchors/ref-photo.png
  jl_step check "$JL" check
  keep_logs check
  jl_step baseline "$JL" baseline
  keep_logs baseline
  cp plans/loop/results.tsv "$JL_OUT/rows"
  cp plans/loop/checked.json "$JL_OUT/checked.json"
  python3 -c 'import hashlib,sys; print(hashlib.sha256(open(sys.argv[1],"rb").read()).hexdigest()[:16])' \
    plans/loop/judge_prompt.txt > "$JL_OUT/prompt-hash"
  # a prompt changed after the clean check
  echo "Look harder." >> plans/loop/judge_prompt.txt
  jl_step edited-cand "$JL" cand 1 "a fault" "a change"
  jl_step edited-round "$JL" round
  keep_logs edited

  # "miss": a text reference; anchors the judges get wrong
  jl_project miss
  jl_judge_plan 2h ref.txt
  echo "MAJORS=1" > art.txt
  echo "a note" > ref.txt
  jl_commit start
  jl_step no-anchor "$JL" check
  keep_logs refused
  jl_anchor wrong-damaged "MAJORS=2"
  jl_step no-ref-anchor "$JL" check
  keep_logs no-ref
  jl_anchor wrong-offsubject "MAJORS=0"
  jl_anchor ref-photo "MAJORS=1"
  jl_step missed "$JL" check
  if [ -e plans/loop/checked.json ]; then echo yes > "$JL_OUT/missed-checked"; fi
  jl_step missed-baseline "$JL" baseline
}

setup() {
  case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) skip "the loop starts shell commands and headless sessions the Unix way" ;;
  esac
  cd "$T/proj" || return 1
}

@test "the score is the confirmed majors over three judges, minors and rejected majors left out" {
  jl_saw baseline
  assert_success
  assert_equal "${#lines[@]}" 1
  # three judges, each with 3 claimed majors of which the second pass rejects 1
  assert_output --partial "score 6"
  assert_equal "$(jl_field score)" 6
  assert_equal "$(jl_field verdict)" keep
  assert_equal "$(jl_field cost)" "1.00"
  run cat plans/loop/faults.md
  assert_output --partial "wanted thing 2"
  assert_output --partial "shown thing 3"
  refute_output --partial "doubtful"
  refute_output --partial "wanted small"
}

@test "each judge is a fresh headless session with the loop's flags, in a neutral folder, two at once at most" {
  # the baseline: three judges and one second pass
  assert_equal "$(wc -l < "$FAKE_CTL/baseline-argv.log" | tr -d ' ')" 4
  run python3 - "$FAKE_CTL/baseline-argv.log" "$TEST_HOME" "$T" <<'PY'
import json, sys
want = ["-p", "--model opus", "--effort medium", "--max-budget-usd 6", "--max-turns 40", "--tools ",
        "--input-format stream-json", "--no-session-persistence"]
bad = []
for line in open(sys.argv[1]):
    rec = json.loads(line)
    flat = " ".join(rec["argv"])
    bad += [f"missing {w!r} in {flat}" for w in want if w not in flat + " "]
    i = rec["argv"].index("--tools")
    if rec["argv"][i + 1] != "":
        bad.append("--tools is not followed by an empty list")
    if not rec["cwd"].startswith(sys.argv[2] + "/.cache/judge-loop/") or rec["cwd"].startswith(sys.argv[3] + "/proj"):
        bad.append(f"judge ran in {rec['cwd']}")
print("\n".join(bad) or "ok")
PY
  assert_output ok
  grep -q "max_workers=AT_ONCE" "$JL"
  grep -qE "^AT_ONCE = 2\b" "$JL"
}

@test "a judge is given the description, the captured files and the reference, and no word of rounds or scores" {
  run python3 - "$FAKE_CTL/baseline-msgs.jsonl" <<'PY'
import json, re, sys
msgs = [json.loads(l) for l in open(sys.argv[1])]
judges = [m for m in msgs if "CLAIM <number>=" not in m["text"]]
bad = []
if len(judges) != 3 or len(msgs) != 4:
    bad.append(f"{len(judges)} judge messages of {len(msgs)}")
for m in msgs:
    if "a calm picture of a heron standing in shallow water" not in m["text"]:
        bad.append("the description is missing")
    if m["images"] != 1:
        bad.append(f"{m['images']} pictures, not the one reference")
    if "MAJORS=3" not in m["text"]:
        bad.append("the captured file is missing")
    for word in ("round", "candidate", "score", "kept", "baseline", "revised", "new version", "commit", "attempt"):
        if re.search(rf"\b{word}", m["text"], re.I):
            bad.append(f"a judge was told {word!r}")
print("\n".join(sorted(set(bad))) or "ok")
PY
  assert_output ok
}

@test "check passes when every judge fails the wrong anchor and no major is confirmed on the reference anchor" {
  jl_saw check
  assert_success
  assert_equal "${#lines[@]}" 1
  assert_output --partial "check: clean"
  # the wrong anchor: 3 judges and a second pass; the reference anchor: 3 judges and nothing to confirm
  assert_equal "$(wc -l < "$FAKE_CTL/check-argv.log" | tr -d ' ')" 7
}

@test "every row carries the hashes of the prompts the clean check froze" {
  local want
  want="$(cat "$JL_OUT/prompt-hash")"
  assert_equal "$(jl_field prompt)" "$want"
  grep -q "$want" "$JL_OUT/checked.json"
  jl_field filter | grep -qE '^[0-9a-f]{16}$'
  jl_saw check
  assert_output --partial "prompts frozen at $want"
}

@test "a prompt changed after the clean check stops the loop until check passes again" {
  assert_file_exist plans/loop/filter_prompt.txt
  jl_saw edited-cand
  assert_failure
  assert_output --partial "run check"
  jl_saw edited-round
  assert_failure
  assert_output --partial "run check"
  assert_equal "$(wc -l < "$FAKE_CTL/edited-argv.log" | tr -d ' ')" 0
}

@test "a reply the script cannot read is asked for once more in the same session" {
  # the three judges of the wrong anchor each got the retry, and no session was started again for it
  assert_equal "$(grep -c "could not read your last reply" "$FAKE_CTL/check-msgs.jsonl")" 3
  assert_equal "$(wc -l < "$FAKE_CTL/check-argv.log" | tr -d ' ')" 7
}

@test "check names the wrong anchor a judge passed and the reference anchor with a confirmed major, and exits non-zero" {
  cd "$T/miss"
  jl_saw missed
  assert_failure
  assert_equal "${#lines[@]}" 1
  assert_output --partial "wrong-offsubject passed by judge 1, 2, 3"
  assert_output --partial "ref-photo has 3 confirmed majors"
  refute_output --partial "wrong-damaged"
  assert_output --partial "plans/loop/judge_prompt.txt"
  assert_file_not_exist "$JL_OUT/missed-checked"
  # nothing runs on prompts that have not passed the check
  jl_saw missed-baseline
  assert_failure
  assert_output --partial "run check first"
}

@test "check wants a wrong anchor; a reference anchor is judged when there is one, and its absence is said" {
  jl_saw no-anchor
  assert_failure
  assert_output --partial "no wrong-* anchor in plans/loop/anchors/"
  assert_equal "$(wc -l < "$FAKE_CTL/refused-argv.log" | tr -d ' ')" 0
  jl_saw no-ref-anchor
  assert_success
  assert_output --partial "check: clean"
  assert_output --partial "no reference anchor"
}
