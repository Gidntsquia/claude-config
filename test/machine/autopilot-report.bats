#!/usr/bin/env bats
# Moved here from test/quick/autopilot.bats: over 5 s there (docs/test-speed.md lists each test).
# not on Windows: autopilot starts detached jobs and needs git worktrees and a Unix process table
# linux only: its tests drive autopilot.py with stand-ins, and no line of it differs by system (autopilot-directions.bats and autopilot.bats still run on a Mac)
# bats file_tags=feature:autopilot
# What a run leaves for the user: the gallery of real outputs, the report (screens and REPORT.md), the cost and time
# beside the baseline run's, and the evaluator started in the pane. Stand-in claude, phone-shot and run-agent
# (test/fixtures/autopilot/).
load ../helpers/common
load ../helpers/autopilot

# One single-builder run, finished, built once for the tests that begin there (from_file_run).
setup_file() { ap_file_run --builders 1; }
setup() { ap_setup; }
teardown() { ap_teardown; }

titles() { grep "^<!-- [0-9]* of " "$D/REPORT.md" | sed 's/^<!-- [0-9]* of [0-9]*: //' | tr '\n' '|'; }

@test "the report is the app, its outputs, the directions tried, the checks, the open notes and the run on two screens, each screen an Answer and sentences" {
  settled
  finished
  run ap report
  assert_success
  assert_output --partial "7 screens, each 780 px wide"
  assert_output --partial "next: cleanup"
  assert_equal "$(grep -c . "$D/report/screens.txt")" 7
  assert_equal "$(titles)" "The app|The answer|Directions tried|What was checked|Open notes|The run|The run (2)|"
  run cat "$D/REPORT.md"
  # every screen opens with an Answer made from the run's data
  assert_output --partial "**Answer:** The app is built and waits for your yes to go on main; all 2 checks pass."
  assert_output --partial '**Answer:** Given "What is the answer?", the app produced this.'
  assert_output --partial "**Answer:** The Tabled builder's version was kept in phase 1."
  assert_output --partial "**Answer:** All 2 checks passed."
  assert_output --partial "**Answer:** No problems are open."
  assert_output --regexp '\*\*Answer:\*\* The run took 1 min and cost \$2\.00 over 1 phase and 1 round\.'
  # the idea sentence is the first quoted bullet under the user's words, whole, though it runs over two lines
  assert_output --partial '- You asked for this: "Make answer.txt hold 42, and say who made it".'
  assert_output --partial '- The command that starts it is "cat answer.txt".'
  assert_output --partial '- "The answer file holds 42" passed.'
  assert_output --partial '- "The who file names its maker" passed.'
  refute_output --partial "failed."
  refute_output --partial "Without a title"
  refute_output --partial "NOTDONE.md has"
  # no sentence of the build's or the checker's, and nothing reads "not recorded"
  refute_output --partial "A file that holds the answer"
  refute_output --partial "not recorded"
  plain_report "$D/REPORT.md"
  # shown, the file is the screen pictures and nothing else: a screen's title and lines are in a comment over its
  # picture, which starts a part of its own, so nothing stands above a screen's banner or is read twice
  run python3 "$REPO/local-tools/common/md2html.py" "$D/REPORT.md"
  assert_equal "$(grep -c . <<<"$output")" 7
  assert_equal "$(grep -c '^<p class="pic" data-part><img alt="screen [1-7]" src="report/0[1-7].png"></p>$' <<<"$output")" 7
  run grep -c '^#' "$D/REPORT.md"
  assert_output 0
  # an output is shown once, inside its screen's picture
  run cat "$D/REPORT.md"
  assert_output --partial "![screen 2](report/02.png)"
  refute_output --partial "![output]"
  assert_equal "$(grep -c '^!\[' "$D/REPORT.md")" 7
  # no check command, no worktree path, nothing cut; a builder, checker or criterion id stands only in the src
  # comments, where each builder's name is tied to its id
  run grep -nE '…|/wt/|grep -q|test "' "$D/REPORT.md"
  assert_failure
  run bash -c 'grep -E "\b[bkc][0-9]+\b" "$1" | grep -vc "^<!-- src: "' _ "$D/REPORT.md"
  assert_output 0
  run grep -c "names: the Plain builder is b1, the Tabled builder is b2, the Tested builder is b3 -->$" "$D/REPORT.md"
  refute_output 0
  run cat "$D/REPORT.md"
  assert_output --partial "- Phase 1 took 1 round, and the Tabled builder's version came out best."
  assert_output --partial "- In phase 1 the other versions were set aside: the Plain builder's (2 of 2 checks) and the Tested builder's (2 of 2 checks)."
  local f
  for f in "$D"/report/0[1-7].html; do
    grep -q 'class="bar">proj - [1-7] of 7<' "$f" || fail "no banner in $f"
    grep -q '<p class="ans"><b>Answer:</b> ' "$f" || fail "no Answer in $f"
    run grep -c "text-overflow\|nowrap\|height:844px" "$f"
    assert_output 0
  done
  grep -q 'src="../gallery/1.png"' "$D/report/02.html"
  run ap status
  assert_output --partial "next: cleanup"
  ap cleanup
  until_status 'next: evaluator'
  assert_equal "$(git worktree list | grep -c .)" 1
  # the builders' branches and the kept one stay
  assert_equal "$(git branch | grep -c 'auto/')" 4
}

@test "an output taller than its screen ends at the last measured line that fits, above the sentence naming the gallery item" {
  # the capture tool measured an output 2000 css px tall that may end at 100, 300 or 900
  echo '{"height": 2000, "cuts": [100, 300.5, 900]}' > "$T/ctl/cuts"
  settled --builders 1
  finished
  test -f "$D/gallery/1.cuts.json"
  ap report
  run cat "$D/report/02.html"
  assert_output --partial '<div class="pic" style="height:300.5px">'
  assert_output --partial "</div>
<p>The output goes on below this screen; gallery item 1 has all of it.</p>"
  run grep -A4 ": The answer" "$D/REPORT.md"
  assert_output --partial '**Answer:** Given "What is the answer?", the app produced this.'
  assert_output --partial "- The output goes on below this screen; gallery item 1 has all of it."
  # an output that fits is shown whole, with no More line
  echo '{"height": 240, "cuts": [100, 200]}' > "$D/gallery/1.cuts.json"
  ap report
  run cat "$D/report/02.html"
  assert_output --partial '<div class="pic" style="height:240px">'
  refute_output --partial "goes on below"
}

@test "a run whose criterion has no short is not reported: the line names the first such criterion" {
  from_file_run
  python3 -c 'import json, sys; p = sys.argv[1]; d = json.load(open(p)); d["criteria"][1].pop("short"); json.dump(d, open(p, "w"))' "$D/criteria.json"
  run ap report
  assert_failure
  assert_output --partial "c2 has no short"
  assert_file_not_exist "$D/REPORT.md"
}

@test "a finding with a title is listed by its title, one without is counted, and the Answer says how many are open" {
  touch "$T/ctl/k1.fail"
  settled --builders 1
  ap worktrees
  ap launch all
  until_status 'next: check 1'
  ap check all
  until_status 'next: round'
  run ap report
  assert_success
  assert_equal "$(titles)" "The app|Directions tried|What was checked|Open notes|The run|The run (2)|"
  run grep -A6 ": Open notes" "$D/REPORT.md"
  assert_output --partial "**Answer:** 2 problems are still open on the version that came closest."
  assert_output --partial '- "Check edited to pass" is an open finding of the checker.'
  assert_output --partial "- Without a title: 1 open problem."
  refute_output --partial "No problems are open"
  run cat "$D/REPORT.md"
  refute_output --partial "the check was edited"
  refute_output --partial "written by hand"
  plain_report "$D/REPORT.md"
  # the checker is told to write the title
  run grep -c 'finding: <title> | ' "$REPO/agents/checker.md"
  refute_output 0
}

@test "after the last phase the gallery is captured from the kept branch, input above output, and the evaluator starts with auto <run-id>" {
  settled
  kept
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
  from_file_run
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

@test "a gallery item whose output cannot be captured has a screen that says so, and the first screen counts it" {
  settled --builders 1
  python3 -c 'import json, sys; p = sys.argv[1]; d = json.load(open(p)); d["gallery"].append({"title": "The missing page", "input": "Show the page", "screen": "text no-such-file.txt"}); json.dump(d, open(p, "w"))' "$D/criteria.json"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  finished
  run cat "$D/jobs/g.r1.done"
  assert_output "1 of 2 captured"
  ap report
  assert_equal "$(titles)" "The app|The answer|The missing page|Directions tried|What was checked|Open notes|The run|The run (2)|"
  run grep -A3 ": The missing page" "$D/REPORT.md"
  assert_output --partial '**Answer:** Given "Show the page", the app'"'"'s output could not be captured.'
  run grep -A7 ": The app" "$D/REPORT.md"
  assert_output --partial "- No picture could be taken of 1 output."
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
  assert_output --partial "**Answer:** No version passed every check with nothing open, so nothing is on main."
  assert_output --partial "- On the version that came closest, 1 of 2 checks pass."
  assert_output --partial "- NOTDONE.md has 1 line on what was not done."
  assert_output --partial "**Answer:** 1 of 2 checks failed: The answer file holds 42."
  assert_output --partial '- "The answer file holds 42" failed.'
  assert_output --partial '- "The who file names its maker" passed.'
  refute_output --partial "checks passed."
  refute_output --partial "lights off"
  # the closest build's not-done line is counted, not printed
  refute_output --partial "night mode"
  run grep -n '/wt/' "$D/REPORT.md"
  assert_failure
  plain_report "$D/REPORT.md"
  run cat "$D/REPORT.md"
  assert_output --partial "- In phase 1 the other versions were set aside: the Plain builder's (0 of 2 checks)."
}

@test "the closest build's open note is listed by its title, and the findings on the build the checker failed are left out" {
  touch "$T/ctl/k1.fail" "$T/ctl/k2.note"
  settled --builders 2
  ap worktrees
  ap launch all
  until_status 'next: check 1; check 2'
  ap check all
  # a note is a finding that goes back: no build is clean, and b2, with one thing open, is closer than b1 with two
  until_status 'checks: b1 fail, b2 open 1.*next: round'
  ap report
  run cat "$D/REPORT.md"
  assert_output --partial '- "Paper not tried" is an open note of the checker.'
  assert_output --partial "**Answer:** 1 problem is still open on the version that came closest."
  refute_output --partial "not tried on paper"
  # the other builder's findings stand only on the Directions tried screen, as what only its checker raised
  run grep -A8 ": Open notes" "$D/REPORT.md"
  refute_output --partial "edited to pass"
  run cat "$D/REPORT.md"
  assert_output --partial "- Only the Plain builder's checker raised \"Check edited to pass\" and 1 problem without a title."
  refute_output --partial "written by hand"
}

@test "a version that changed no file of its own is told apart by its code files and lines, and compiled files are not listed" {
  echo 'b1 is the shortest. b2 keeps the rules in one place' > "$T/ctl/j.reason"
  echo 'seq 12 > tool.py' > "$T/ctl/b1.files"
  echo 'seq 5 > tool.py; mkdir -p core; seq 3 > core/__init__.py; seq 20 > core/count.py; : > core/empty.py' > "$T/ctl/b2.files"
  echo 'seq 8 > tool.py; mkdir -p tests/notes tests/__pycache__; for n in a b c; do echo note > tests/notes/$n.md; done; seq 30 > tests/test_tool.py; echo x > tests/__pycache__/test_tool.pyc' > "$T/ctl/b3.files"
  settled
  built
  ap judge
  until_status 'next: phase'
  ap report
  run cat "$D/REPORT.md"
  # an id the judge wrote at the start of a sentence becomes a name that starts with a capital
  assert_output --partial "said: \"The Plain builder's version is the shortest. The Tabled builder's version keeps the rules in one place.\""
  # an empty code file counts, with 0 lines
  assert_output --partial "- Only the Plain builder's first version kept all its code in one file, tool.py with 12 lines; the Tabled builder's had 4 code files with 28 lines and the Tested builder's 2 code files with 38 lines."
  assert_output --partial "- Only the Tabled builder's first version changed core/ (3 files)."
  assert_output --partial "- Only the Tested builder's first version changed tests/notes/ (3 files) and tests/test_tool.py."
  refute_output --partial "pycache"
  refute_output --partial "nothing only it had"
  plain_report "$D/REPORT.md"
}

@test "the last screen shows dollars, tokens, the times and the builds, beside the project's baseline.json when no run is named" {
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
  finished
  # 20 min of questions, 40 min until the first launch, 2 h 5 min of work
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); f = s["finished"]; s.update(launched=f - 7500, started=f - 9900, created=f - 11100); json.dump(s, open(p, "w"))' "$D/state.json"
  run ap report
  assert_success
  # the direction session, 3 builders, 3 checkers and the judge: 8 headless sessions of the stand-in, $0.25 and
  # 100 tokens each
  assert_output --partial '$2.00, 2,300 tokens'
  run grep -A9 ": The run$" "$D/REPORT.md"
  assert_output --partial '**Answer:** The run took 3 h 5 min and cost $2.00 over 1 phase and 1 round.'
  assert_output --partial '- It cost $2.00 (the earlier run: $13.12).'
  assert_output --partial "- It used 2,300 tokens (the earlier run: 18.55 million)."
  assert_output --partial "- Asking you took 20 min (the earlier run: 35 min)."
  assert_output --partial "- Waiting for the first builder took 40 min (the earlier run: 2 h 1 min)."
  assert_output --partial "- The work took 2 h 5 min (the earlier run: 29 min)."
  assert_output --regexp '- It began at [0-9]+:[0-9]{2} [AP]M ET and ended at [0-9]+:[0-9]{2} [AP]M ET\.'
  assert_output --partial "- The run started 3 builder sessions and kept 1 version."
  run python3 -c 'import json, sys; j = json.load(open(sys.argv[1]))["jobs"]["b1.r1.a1"]; print(j["dollars"], j["seconds"], j["turns"], j["tokens"], j["model"])' "$D/state.json"
  assert_output "0.25 1.5 3 100 claude-test-1"
  # a run of a few seconds is 1 min, never 0
  rm "$P/plans/auto/baseline.json"
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); f = s["finished"]; s.update(launched=f - 3, started=f - 4, created=f - 5); json.dump(s, open(p, "w"))' "$D/state.json"
  ap report
  run grep -A7 ": The run$" "$D/REPORT.md"
  assert_output --partial "- The work took 1 min."
  refute_output --partial "earlier run"
}

@test "a run without gallery items shows its screen captures, titled by the captured file, each saying no input was recorded" {
  settled --builders 1
  python3 - "$D/criteria.json" <<'PY2'
import json, sys
d = json.load(open(sys.argv[1]))
d.pop("gallery")
d["criteria"][0]["screen"] = "text answer.txt"
d["criteria"][0]["text"] = "A plain text page. The answer is 42."
d["criteria"][1]["text"] = "A plain text page. It names the builder."
json.dump(d, open(sys.argv[1], "w"))
PY2
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  built
  ap judge
  until_status 'next: phase'
  ap phase
  until_status 'next: report'
  run ap gallery
  assert_output --partial "no gallery items"
  run ap report
  assert_success
  assert_equal "$(titles)" "The app|Output 1: answer|Output 2: who|Directions tried|What was checked|Open notes|The run|The run (2)|"
  run cat "$D/REPORT.md"
  refute_output --partial "plain text page"
  assert_output --partial '- "The answer file holds 42" passed.'
  # an output nobody wrote an input for says so in its Answer, and nothing else reads "recorded"
  assert_equal "$(grep -c "recorded" "$D/REPORT.md")" 2
  assert_equal "$(grep -c "^\*\*Answer:\*\* The app produced this; no input was recorded for it.$" "$D/REPORT.md")" 2
  test "$(grep -c '^!\[' "$D/REPORT.md")" -le 16
  run cat "$D/gallery/index.html"
  assert_output --partial '<h2>Output 1: answer</h2>'
  refute_output --partial 'plain text page'
}

@test "lines that do not fit one screen go on to the next, whole, under the same Answer, and the report stays at 16 screens" {
  settled --builders 1
  # 40 criteria with the longest short allowed: more than one screen of Pass lines
  python3 - "$D/criteria.json" <<'PY2'
import json, sys
d = json.load(open(sys.argv[1]))
for i in range(3, 41):
    d["criteria"].append({"id": "c%d" % i, "text": "who.txt is there", "short": ("Check number %02d of the long list " % i + "x" * 60)[:60], "check": "test -e who.txt", "passes": False})
json.dump(d, open(sys.argv[1], "w"))
PY2
  python3 -c 'import json, sys; p = sys.argv[1]; s = json.load(open(p)); s.pop("criteria_sha"); json.dump(s, open(p, "w"))' "$D/state.json"
  finished
  run ap report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial ": What was checked (2)"
  assert_output --partial '- "Check number 40 of the long list'
  refute_output --partial "…"
  assert_equal "$(grep -A1 ': What was checked' "$D/REPORT.md" | grep -c '^\*\*Answer:\*\* All 40 checks passed.$')" "$(grep -c ': What was checked' "$D/REPORT.md")"
  test "$(grep -c '^!\[' "$D/REPORT.md")" -le 16
  plain_report "$D/REPORT.md"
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

@test "report --against: dollars, tokens and the four times carry that run's figures from its files, a session without a result line priced too" {
  from_file_run
  # the earlier run: 20 min of questions, 10 min to the first launch, 1 h of work; one session with a result line
  # ($0.50 for 1,000 tokens) and one killed before its result (500 tokens, so $0.25 at the same rate)
  mkdir -p "$T/old/logs"
  python3 - "$T/old" <<'PY'
import json, sys, time
d, t = sys.argv[1], time.time()
json.dump({"run": "0000-old", "project": "/nowhere/old", "created": t - 7200, "started": t - 6000, "launched": t - 5400,
           "finished": t - 1800, "reported_at": t - 1700, "builders": 1, "round": 1}, open(d + "/state.json", "w"))
init = json.dumps({"type": "system", "subtype": "init", "model": "claude-test-1"}) + "\n"
open(d + "/logs/b1.r1.a1.log", "w").write(init + json.dumps({"type": "result", "total_cost_usd": 0.5, "duration_ms": 1000, "num_turns": 2,
                                                             "usage": {"input_tokens": 1000}}) + "\n")
open(d + "/logs/k2.r1.a1.log", "w").write(init + json.dumps({"type": "assistant", "message": {"id": "m1", "usage": {"input_tokens": 500}}}) + "\n")
PY
  run ap report --against "$T/none"
  assert_failure
  assert_output --partial "not a run folder"
  run ap report --against "$T/old"
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial '- It cost $0.75 (the earlier run: $0.75).'
  assert_output --partial "- It used 300 tokens (the earlier run: 1,500)."
  assert_output --partial "- Asking you took 1 min (the earlier run: 20 min)."
  assert_output --partial "- Waiting for the first builder took 1 min (the earlier run: 10 min)."
  assert_output --partial "- The work took 1 min (the earlier run: 1 h 0 min)."
  assert_output --partial "- The whole run took 1 min (the earlier run: 1 h 30 min)."
  assert_equal "$(grep -c '(the earlier run: ' "$D/REPORT.md")" 6
  # what the dollars do not hold is said, in a sentence like the rest of the run screen
  assert_output --partial "- The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls."
  plain_report "$D/REPORT.md"
  # the folder is remembered: the next report needs no flag
  ap report
  assert_equal "$(grep -c '(the earlier run: ' "$D/REPORT.md")" 6
}

@test "the run screen says what each part of the system did, and names the parts a run did not exercise" {
  from_file_run
  # a Python warning is an error here: the report prints none
  run env PYTHONWARNINGS=error "$A" report
  assert_success
  run cat "$D/REPORT.md"
  assert_output --partial "- Phase 1 took 1 round, and the Plain builder's version came out best."
  refute_output --partial "set aside"
  assert_output --partial "- On the versions kept, the checkers found 0 problems: 0 fixed, 0 left with the builder's reason, 0 still open."
  assert_output --partial "- No judge ran, because no round had two versions to compare."
  assert_output --partial "- The merge waits for your yes."
  # one builder, one phase, one clean round: only the directions, the merge wait and the cost cap were exercised
  assert_output --partial "- This run did not exercise these parts of the system: phase seed, findings send-back, checker tests, reseed, judge."
  refute_output --partial "stopped"
}
