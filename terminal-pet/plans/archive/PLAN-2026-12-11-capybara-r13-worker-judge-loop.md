# Spec: capybara round 13: a worker/judge loop that keeps only measured gains, with judges that stay strict without forced faults

## Ask
"the worker has made excellent progress on the capybara. However, it seems now to be in a loop and not actually be improving the capybara with each step. Investigate and research possible fixes"
- By eye now: "It’s pretty good. There were a few rounds where it looked good, and it still looks good now. But, the sitting animation is still weirdly contorted. My main focus is getting the worker/judge loop to figure this out themselves and fix it without my input"
- Purpose: "Yes, repair the loop (Recommended)"
- Improvement: "Option 1 combined with option 2 if possible. I like both" (autoresearch: keep or reset; OPRO: scored history, several tries); reading confirmed: "Yes, but 3 candidates"
- On judges seeing earlier rounds: "my concern is that giving the judges vision of past rounds will make them too generous after enough rounds have passed. They may also get sycophantic at some point."
- Ideas: "Neutral judge prompt, Judges find the worst animation, Mechanical posture checks, Worker discipline, I want online research backed by other people implementing similar LLM as judge systems"
- Strict judge: "Option 2 and 3" (cubic: reason and confidence per fault; Uber: second pass filters faults); the prompt's three lines: "Remove all three, prove it still fails rejects (Recommended)"
- Goalposts: "I don’t want to make the goalposts easier"
- Stop rule: "Keep no cap"; pass rule: "Option 4; if it doesn’t pass after a certain amount of time (8 hrs) I will come back to the planner and see if we can improve things so that it does eventually pass"; reading confirmed: "Yes, stop at 8 h with a report (Recommended)"
- Plan order: "Yes, lead with the loop progressing"
- Carried from the round-12 plan: "I want a strong resemblance to a capybara, not one that can maybe be one if you squint"; "Blind first, then photos"; "Must fail what I rejected"; "Blind panel, all must agree"; "Only at the end"; "The worker should only schedule to relaunch itself once per turn end, not on a repeating 5 minute schedule"

## What to build
"the worker has made excellent progress on the capybara. However, it seems now to be in a loop and not actually be improving the capybara with each step. Investigate and research possible fixes": the loop is repaired so that "the worker/judge loop ... figure this out themselves and fix it without my input", the contorted sitting animation being the test, without making "the goalposts easier".

## Done when
1. `plans/r13/results.tsv` shows, per round, three judged candidates, and the kept total of majors never rises from one kept row to the next (R1-R5).
2. `plans/r13/JUDGE_LOG.md` opens with calibration lines where all three judges FAIL the round-11 and round-9 sets under the new prompt and second pass (R6-R9).
3. Within the first three rounds the judges' ranking puts a sitting animation (seated, situp or getup) worst, and candidates work on it (R10-R13).
4. The run ends with a PASS line, or after 8 hours with `plans/r13/REPORT.md` and the kept best checked out (R14-R16).

## Facts
Research ran after rounds 1 and 2 (the round-2 and later options rested on why the loop stalls and on published judge systems); tier repo plus external, six open questions, deepened at the user's request.
- Why the loop stalls, with totals per round, the prompt lines and reversed parameters: `plans/research/loop-stall.md`, "Why the loop stalls".
- The seated frames, the missing sitting photo and what `measure` covers: same file, "The seated animations".
- autoresearch, OPRO and their reported results: same file, "Published systems: keeping only what improves".
- cubic, Uber uReview and CriticGPT: same file, "Published systems: strict judges without forced findings".
- What makes a judge go soft (framing, grading its own work): same file, "Published systems: judges that go soft".
- A judge costs about $0.90 per judged set; a three-candidate round about $8 plus the second pass (round-20 `result.json`, 09:43 ET).
- Round 21 (a05fd1a) was committed and dumped to `plans/r12/round-21/` but has no log line (JUDGE_LOG.md, 09:39 ET).

## Requirements
Parts from: "it seems now to be in a loop and not actually be improving the capybara with each step" and "getting the worker/judge loop to figure this out themselves and fix it without my input"

A. Each step improves or is undone: serves done-check 1
1. (user, "autoresearch: keep or reset") A judged set's score is its count of confirmed majors (R8) summed over three judges and all animations. The first round scores a05fd1a as the first kept best.
2. (user, "Yes, but 3 candidates") Each round builds three candidates from the kept best, each a different change to the same target animation (R11), and the panel scores each one separately.
3. (user) The lowest-scoring candidate is kept only if its score is below the kept best's, all three judges name the animal blind, and its posture-check failures (R12) do not exceed the kept best's; otherwise git returns to the kept best.
4. (user, "OPRO: scored history") `plans/r13/results.tsv` gets one row per candidate: round, commit, score, majors per animation, posture failures, status keep/discard/crash, parameters changed old→new. Rounds 1-20 are imported with status `old-prompt`.
5. (user, "Worker discipline") Before building, the worker reads the 20 best rows and every row for the target animation; no candidate sets a parameter within 5% of a value a `discard` or `old-prompt` row already tried for the same fault.

B. Judges strict without forced faults: serves done-check 2
6. (user, "Remove all three") `scripts/capy_panel_prompt.txt` loses the rejected-drawing sentence, the three-fault minimum and "when unsure, rate it major"; the parser accepts zero faults for an animation.
7. (user, cubic) Each fault line states what the photo shows, what the drawing shows instead, then part, major/minor and a confidence 1-5; a fault missing the photo comparison is not parsed.
8. (user, Uber) One second-pass call per judged set sees each major with its frames and photo and answers `CONFIRM` or `REJECT`; a major counts when confirmed. Second-pass prompt: `scripts/capy_panel_filter.txt`.
9. (user, "prove it still fails rejects") Before round 1 the whole pipeline judges `plans/r11/round-3/ans` and `plans/r12/calib-r9`. If any judge passes either: the prompts are tightened and calibration repeats; else both prompts are frozen and their hashes logged every round.

C. The loop finds what looks wrong by itself: serves done-check 3
10. (user, "Judges find the worst animation") Seated, situp and getup are judged beside a sitting sheet built from `plans/r8/ref/sitting_sideways.jpg`; each animation's reply opens with one sentence naming what looks most wrong overall.
11. (user) A last step shows each judge one strip per animation, order shuffled per judge, ranked worst to best. The round's target is the animation ranked worst by most judges among those with a confirmed major; ties go to the higher score.
12. (user, "Mechanical posture checks") `capy_parts.py measure` also covers seated and every in-between: spine length within 10% of standing (assumed), hip moving at most one cell between consecutive situp or getup frames. Failures are listed per frame.
13. (user) Within the target animation, faults named by two or more judges are worked first; faults from one judge are recorded in the table and worked once they recur in a later round.

D. Ending: serves done-check 4
14. (user, "all three judges, no major fault, all animations at once") PASS = all three judges name the animal blind and no confirmed major remains in any animation. No round cap.
15. (user, "stop at 8 h with a report") Eight hours after round 1 starts (time kept in `plans/WORKER_NOTES.md` across relaunches), the worker finishes its round, checks out the kept best, writes `plans/r13/REPORT.md` and schedules no relaunch.
16. (default) The report gives score by round, majors per animation by round, the target and three changes of each round with status, judge agreement per fault, and the posture failures still open.
17. (user, "Only at the end") After PASS: `plans/stills/capy-r13-<animation>-strip.png` per animation, `cargo install --path .`, tests, clippy and fmt clean, squid, cat and dog output byte-identical.
also, built after the above: `AGENTS.md` and the wiki name the round-13 loop; a turn ending before PASS or 8 hours schedules exactly one relaunch.

## Constraints
Rust, crossterm + ratatui + rand 0.9; Python run with `-I` from `plans/r8/venv`. Changes only in `src/capybara*.rs`, `scripts/`, capybara tests, `plans/`, `AGENTS.md`, wiki. Judges stay `claude -p --model opus --effort medium`, no tools, fresh for every judged set; no judge sees another candidate, an earlier round, a score, or any word that a set is new or revised. Both prompts follow `docs/agent-style.md`: plain wording, numbered steps, a reason with each rule, a fixed reply format because a script reads it, a finding defined as a part that differs from the photo, drawing style not being one. Neither prompt names the animal. Candidates are built one at a time on the shared machine (`CARGO_BUILD_JOBS=2` when busy). No AskUserQuestion, no user checkpoints. Clock times in ET.

## Acceptance criteria
- [ ] Done 1 / R1-R5: `results.tsv` has three rows per round; every `keep` row's score is below the previous `keep` row's; `git log` shows each kept commit and no discarded one on `main`; no repeated parameter value for one fault.
- [ ] Done 2 / R6-R9: `grep -c "three" scripts/capy_panel_prompt.txt` and a grep for "rejected" print 0; the log's first lines show three FAILs on each rejected set; the prompt hashes match in every round line.
- [ ] Done 3 / R10-R13: the round-1 to round-3 reply files hold a ranking and an overall sentence; the target column names seated, situp or getup at least once; `measure` prints seated and in-between lines.
- [ ] Done 4 / R14-R16: the log ends in PASS, or `REPORT.md` exists with all five tables, `git status` is clean on the kept best and `mcp__run-agent__jobs` lists no worker job.
- [ ] R17 (after PASS only): strips newer than the PASS commit; `cargo test && cargo clippy --all-targets -- -D warnings && cargo fmt --check` clean.
