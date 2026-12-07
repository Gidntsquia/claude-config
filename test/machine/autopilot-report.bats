#!/usr/bin/env bats
# Moved here from test/quick/autopilot.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# bats file_tags=feature:autopilot
# What a run leaves for the user: the gallery of real outputs, the report (screens and REPORT.md), the cost and time
# beside the baseline run's, and the evaluator started in the pane. Stand-in claude, phone-shot and run-agent
# (test/fixtures/autopilot/).
load ../helpers/common
load ../helpers/autopilot

setup() { ap_setup; }
teardown() { ap_teardown; }

titles() { grep "^## " "$D/REPORT.md" | sed 's/^## [0-9]* of [0-9]*: //' | tr '\n' '|'; }

@test "the report is five parts in order, on phone screens of at most 60 words, with no id, command or worktree path" {
  settled
  merged
  run ap report
  assert_success
  assert_output --partial "5 screens of 780x1688"
  assert_output --partial "next: cleanup"
  assert_equal "$(grep -c . "$D/report/screens.txt")" 5
  assert_equal "$(titles)" "What was built|The answer|What was checked|Does not work yet|The run|"
  run cat "$D/REPORT.md"
  assert_output --partial "- A file that holds the answer, made by"
  assert_output --partial "- Start it: cat answer.txt"
  assert_output --partial "- It is on main. 2 of 2 checks pass there."
  assert_output --partial "- Input: What is the answer?"
  assert_output --partial "- Pass: The answer file holds 42"
  assert_output --partial "- Pass: The who file names its maker"
  assert_output --partial "- Nothing known."
  assert_output --partial "![screen 2](report/02.png)"
  assert_output --partial "![output](gallery/1.png)"
  # R2: no builder, checker or criterion id, no check command, no worktree path, nothing cut
  run grep -nE '…|\bc[12]\b|\bb[1-3]\b|\bk[1-3]\b|/wt/|grep -q|test "' "$D/REPORT.md"
  assert_failure
  test "$(report_words "$D/REPORT.md")" -le 60
  local f
  for f in "$D"/report/0[1-5].html; do
    grep -q 'class="bar">proj - [1-5] of 5<' "$f" || fail "no banner in $f"
    run grep -c "text-overflow\|nowrap" "$f"
    assert_output 0
  done
  grep -q 'src="../gallery/1.png"' "$D/report/02.html"
  run ap status
  assert_output --partial "next: cleanup"
  ap cleanup
  until_status 'next: evaluator'
  assert_equal "$(git worktree list | grep -c .)" 1
  assert_equal "$(git branch | grep -c 'auto/')" 3
}

@test "after the merge the gallery is captured on main, input above output, and the evaluator starts with auto <run-id>" {
  settled
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: gallery'
  run ap evaluator
  assert_failure
  assert_output --partial "report and cleanup come first"
  run ap gallery
  assert_success
  until_status 'next: report'
  test -f "$D/gallery/index.html"
  test -f "$D/gallery/1.png"
  run python3 -c 'import sys; t = open(sys.argv[1]).read(); print(t.index("The answer") < t.index("What is the answer?") < t.index("1.png"))' "$D/gallery/index.html"
  assert_output True
  ap report
  ap cleanup
  until_status 'next: evaluator'
  run ap evaluator
  assert_success
  assert_output --partial "next: done"
  rid="$(basename "$D")"
  run cat "$T/ctl/run-agent"
  assert_output "--relaunch evaluator \"auto $rid\""
  until_status 'next: done'
  # the orchestrator reads the list of screens, never a picture; the evaluator's file knows the prompt
  run grep -c 'S evaluator' "$REPO/agents/orchestrator.md"
  refute_output 0
  run grep -c 'screens.txt' "$REPO/agents/orchestrator.md"
  refute_output 0
  run grep -c 'auto <run-id>' "$REPO/agents/evaluator.md"
  refute_output 0
}

@test "an evaluator that cannot take the pane leaves the step open and gives the command to run" {
  settled --builders 1
  merged
  ap report
  ap cleanup
  touch "$T/ctl/run-agent.fail"
  run ap evaluator
  assert_failure
  assert_output --partial "not started"
  assert_output --partial "claude --agent evaluator \"auto $(basename "$D")\""
  run ap status
  assert_output --partial "next: evaluator"
}

@test "a gallery item whose output cannot be captured is listed under Does not work yet" {
  settled --builders 1
  python3 -c 'import json, sys; p = sys.argv[1]; d = json.load(open(p)); d["gallery"].append({"title": "The missing page", "input": "Show the page", "screen": "text no-such-file.txt"}); json.dump(d, open(p, "w"))' "$D/criteria.json"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  merged
  run cat "$D/jobs/g.r1.done"
  assert_output "1 of 2 captured"
  ap report
  assert_equal "$(titles)" "What was built|The answer|The missing page|What was checked|Does not work yet|The run|"
  run grep -A3 ": Does not work yet" "$D/REPORT.md"
  assert_output --partial "- The missing page: no picture of this output could be taken"
}

@test "a failed criterion is listed by its short line, and a discarded build adds nothing to the report" {
  # b1 fails both criteria and holds a not-done line; b2, the closest build, fails one
  touch "$T/ctl/b1.worse" "$T/ctl/b2.bad"
  echo "the discarded build left the lights off" > "$T/ctl/b1.notdone"
  echo "the closest build has no night mode" > "$T/ctl/b2.notdone"
  settled --builders 2
  ap worktrees
  ap launch all
  until_status 'next: check 1; check 2'
  ap check all
  until_status 'next: round'
  run ap report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial "- Nothing is on main yet: no build has passed every check."
  assert_output --partial "- The closest build passes 1 of 2 checks."
  assert_output --partial "- Fail: The answer file holds 42"
  assert_output --partial "- Pass: The who file names its maker"
  refute_output --partial "lights off"
  refute_output --partial "Nothing known"
  run grep -A4 ": Does not work yet" "$D/REPORT.md"
  assert_output --partial "- The answer file holds 42"
  assert_output --partial "- the closest build has no night mode"
  run grep -nE '\bc[12]\b|\bb[12]\b|/wt/' "$D/REPORT.md"
  assert_failure
}

@test "the kept build's checker notes are listed, and the findings on a build the checker failed are not" {
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note"
  settled --builders 2
  ap worktrees
  ap launch all
  until_status 'next: check 1; check 2'
  ap check all
  until_status 'checks: b1 fail, b2 pass'
  merged_from_here() { ap judge >/dev/null; until_status 'next: merge' && ap merge >/dev/null && until_status 'next: gallery' && ap gallery >/dev/null && until_status 'next: report'; }
  merged_from_here
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial "- the answer was not tried on paper"
  refute_output --partial "edited to pass"
  refute_output --partial "written by hand"
  refute_output --partial "Nothing known"
}

@test "the last screen shows dollars, tokens, the three times and the builds, each beside the baseline run's" {
  settled
  # the project's interactive sessions: one message counted once though it is logged twice, one from before the run
  slug="$(printf '%s' "$P" | sed 's/[^A-Za-z0-9]/-/g')"
  export AUTOPILOT_PROJECTS="$T/projects"
  mkdir -p "$T/projects/$slug"
  python3 - "$T/projects/$slug/s.jsonl" <<'PY'
import datetime, json, sys, time
def line(mid, n, ago):
    ts = datetime.datetime.fromtimestamp(time.time() - ago, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    return json.dumps({"type": "assistant", "timestamp": ts, "message": {"id": mid, "usage": {"input_tokens": n, "output_tokens": 0}}}) + "\n"
open(sys.argv[1], "w").write(line("m1", 1000, 0) + line("m1", 1000, 0) + line("m2", 500, 0) + line("old", 7000000, 86400))
PY
  echo '{"run": "0000-base", "dollars": 13.12, "tokens": 18550000, "asking_s": 2100, "waiting_s": 7260, "working_s": 1740, "started": 3, "stopped": 0, "kept": 1}' > "$P/plans/auto/baseline.json"
  merged
  # 20 min of questions, 40 min until the first launch, 2 h 5 min of work
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); f = s["finished"]; s.update(launched=f - 7500, started=f - 9900, created=f - 11100); json.dump(s, open(p, "w"))' "$D/state.json"
  run ap report
  assert_success
  # 3 builders, 3 checkers and the judge: 7 headless sessions of the stand-in, $0.25 and 100 tokens each
  assert_output --partial '$1.75, 2,200 tokens'
  run grep -A7 ": The run" "$D/REPORT.md"
  assert_output --partial '- Cost: $1.75 (was $13.12)'
  assert_output --partial "- Tokens: 2,200 (was 18.55 million)"
  assert_output --partial "- Asking you: 20 min (was 35 min)"
  assert_output --partial "- Waiting: 40 min (was 2 h 1 min)"
  assert_output --partial "- Working: 2 h 5 min (was 29 min)"
  assert_output --partial "- Builds: 3 started, 0 stopped, 1 kept (was 3, 0, 1)"
  run python3 -c 'import json, sys; j = json.load(open(sys.argv[1]))["jobs"]["b1.r1.a1"]; print(j["dollars"], j["seconds"], j["turns"], j["tokens"], j["model"])' "$D/state.json"
  assert_output "0.25 1.5 3 100 claude-test-1"
  # a run of a few seconds is 1 min, never 0
  rm "$P/plans/auto/baseline.json"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); f = s["finished"]; s.update(launched=f - 3, started=f - 4, created=f - 5); json.dump(s, open(p, "w"))' "$D/state.json"
  ap report
  run grep -A7 ": The run" "$D/REPORT.md"
  assert_output --partial "- Working: 1 min"
  refute_output --partial "was"
}

@test "an older run's gallery screens are titled by the captured file and leave out the sentences all items share, and a long line splits after a clause" {
  settled --builders 1
  # two screen criteria whose texts open with the same sentence; the first is longer than a screen, with one comma
  a="$(python3 -c 'print(" ".join("first%d" % i for i in range(1, 31)))')"
  b="$(python3 -c 'print(" ".join("second%d" % i for i in range(1, 41)))')"
  python3 - "$D/criteria.json" "$a, $b." <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
d.pop("gallery")
for c in d["criteria"]:
    c.pop("short")
d["criteria"][0]["screen"] = "text answer.txt"
d["criteria"][0]["text"] = "A plain text page. The answer is 42 " + sys.argv[2]
d["criteria"][1]["text"] = "A plain text page. It names the builder."
json.dump(d, open(sys.argv[1], "w"))
PY
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  ap gallery
  run ap report
  assert_success
  run python3 - "$D/REPORT.md" <<'PY'
import re, sys
s = open(sys.argv[1]).read()
for part in re.split(r"^## ", s, flags=re.M)[1:]:
    title, body = part.split("\n", 1)
    if ": Output " in title:
        print("gallery:", title.split(": ", 1)[1], "|", "plain" if "A plain text page." in body else "own")
lines = s.splitlines()
for i, l in enumerate(lines):
    if l.startswith("- Continued: "):
        prev = [x for x in lines[:i] if x.startswith("- ")][-1]
        print("split after:", prev.split()[-1], "| goes on:", l.split()[2])
PY
  assert_line "gallery: Output 1: answer | own"
  assert_line "gallery: Output 2: who | own"
  assert_line "split after: first30, | goes on: second1"
  # an older run has no input: its caption is what to look for
  run cat "$D/gallery/index.html"
  assert_output --partial '<div class="lab">What to look for</div>'
  refute_output --partial '<div class="lab">Input</div>'
}

@test "a run from before the new fields still reports: whole criterion text, its screen captures as the gallery" {
  settled --builders 1
  # the criteria as an older run wrote them: no short, no gallery, a text longer than one screen
  long="$(python3 -c 'print(" ".join("word%d" % i for i in range(1, 91)))')"
  python3 - "$D/criteria.json" "$long" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
d.pop("gallery")
for c in d["criteria"]:
    c.pop("short")
d["criteria"][0]["text"] = "answer.txt holds 42. " + sys.argv[2]
json.dump(d, open(sys.argv[1], "w"))
PY
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  built
  ap judge
  until_status 'next: merge'
  ap merge
  until_status 'next: report'
  run ap gallery
  assert_output --partial "no gallery items"
  run ap report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial "word1 "
  assert_output --partial "word90"
  assert_output --partial "- Pass: who.txt names the builder"
  assert_output --partial "![output](gallery/1.png)"
  refute_output --partial "…"
  test "$(report_words "$D/REPORT.md")" -le 60
  test "$(grep -c '^## ' "$D/REPORT.md")" -le 10
  test -f "$D/gallery/index.html"
}

@test "a refused action and an assumption reach ASSUMED.md" {
  echo '[{"tool_name": "Bash", "tool_input": {"command": "rm -rf build-cache"}}]' > "$T/ctl/b1.denials"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  run ap assume "took the first reading of the directive"
  assert_success
  run cat "$D/ASSUMED.md"
  assert_output --partial "rm -rf build-cache"
  assert_output --partial "took the first reading"
}
