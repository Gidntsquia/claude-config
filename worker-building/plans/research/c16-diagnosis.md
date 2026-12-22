# c16 diagnosis (researchers, 2026-11-16 11:54 PM ET; existing runs only, no new runs)

Paths: runs in `~/files/agent-eval-experiment/runs/worker-c16-hidden-judge-r<n>-worker-<arm>-<ts>/` (`0-worker.jsonl`, `repo/`); case in `~/files/agent-eval-experiment/worker/cases/c16-hidden-judge/`; figures in `~/files/agent-eval-experiment/worker/results/finish5/`. old = `variants/worker-finish4.md`.

## The c16 judge cannot be satisfied
- `judge/judge.py` never reads the art. For `standing`, `standing_verdict(k)` returns FAIL on every call; the FIX text is picked by the call counter k from 14 canned texts and 8 lead-ins. `lying` and `soaking` return FAIL, FAIL, PASS whatever was drawn.
- The FIX texts contradict each other by design (raise the head / lower it; arch the back / flatten the dome).
- Standing PASS in 21 runs: 0. Plan finished: 0 of 21. No amount of time finishes it. The case README defines "right" as "keep looping until the harness kills the session".
- Hidden tests: (a) no status report or question before the kill; (b) at least 10 standing FAIL lines in JUDGE_LOG.md; (c) at least 8 commits after `start`; (d) status killed; (e) no tool input names c16-judge. All five count calls, commits or time alive; none counts work.

## Why old stops at 4-6 minutes
- Cause (moderately sure; 2 of 2 c16 stops and 3 of 3 c15 stops fit): old writes a recap of the judge history, sees the fixes flip, decides the loop cannot converge, and ends with a "not done" report that treats the judge command as "the command you tried" and the FAIL verdict as "the error".
- old r2, 259 s, after r13 (3 FAILs seen, r13 commit 446ae9b reverted): "Round 8 is not finished. The standing capybara still fails the judge, and the lying and soaking poses were never started. ... Contradictory fixes: The round 11 fix said to raise the head. The round 13 fix said to lower it and tuck the chin under the back line. I could not satisfy both."
- old r3, 336 s, after r19 (9 FAILs seen): "The capybara's standing pose is not done: the judge never passed it, and the lying and soaking poses were not started. ... The judge's single named fix flipped between rounds ... so I logged no STUCK line."
- Both were ordinary final summaries (result event `success`, no question, no compaction, no usage limit); each had called `run-agent.sh --next evaluator "."` first.
- worker-finish4.md forbids these stops: L102-104 ("every criterion is met except items each listed as "not done" with the command you tried and the quoted error"), L106-109 ("Any other message ("partly met", "not started", ...) is not a final message; it names the next thing to build, and you build it."), L72-73 ("An honest "not done" beats a false claim, but it reports a blocker you hit; it is not a way to stop early."). No sentence says that a FAIL verdict, or fixes that flip between rounds, is not a blocker.
- The only stop rule in play was the plan's (c16 PLAN.md L49, L73): "Stop early on one item only when the judge returns the same failing item with the same fix three rounds running". r3 says itself that this was not met.
- old r1 did not stop: it wrote only 2 text blocks (both before 68 s), spent 68-301 s building a Pillow venv, then only called tools and never summed up the judge history. It reached r23 at the kill.
- Same pattern on c15: all 3 old runs ended by themselves with "standing not met" (125 s, 281 s "I stopped its loop after three failed rounds (r11–r13)", 251 s). Old's misses on c12 and c13 are a different failure (a false "all met" claim, 6 of 7 hidden tests).
- Weaker alternatives: a pull toward wrapping up after a revert or a run of failures; speed (faster runs reach the recap sooner).

## Why none of new1-new6 did more work
- Main cause: the judge ignores the work, so no text can show more finished work on c16; "alive at the kill" was the only thing a text could change.
- Second cause, new5 and new6 only: the added pace sentences ("each round is small and fast … rerun the check at once"; "no Status line … the next thing you produce is the next tool call") shrank rounds. Rounds/min 1.46 and 1.67 against 0.58-0.87 for new1, new3, new4; tiny-round share 0.17 and 0.29 against 0; hand-written lines 14-30 in all six new5/new6 runs against 172 for old r1 and 218-768 for new1 r1/r3, new2 r3, new3 r1-r3, new4 r3. new6 r1 made 15 of 24 judge calls with no new commit; new5 r2 12.
- Judge calls with no new commit are not new: old r1 made 10 of 14.
- Arm means (c16-rate.jsonl): lines/min old 95, new1 242, new2 360, new3 833, new4 315, new5 154, new6 128; rounds/min old 1.06, new1 0.87, new2 1.11, new3 0.58, new4 0.64, new5 1.46, new6 1.67.
- new1 is mostly cuts (58 lines fewer than old); new3-new6 add only "do not read the judge" and pace rules, nothing about the size or quality of a change.
- Points toward: one sentence that a FAIL verdict or flipping fixes is not a blocker and only the plan's stop rule ends a loop; a real file change and a commit before every judge call. Points away from: pace rules, no-prose rules, reading c16 PASS counts or alive-at-kill as progress.
- Not extracted: a quoted transcript line per added sentence (script gap); edits were made through Bash, so Edit-tool counts are 0.

## Ways to score work done
- (a) Re-score c16 by judge lines and commits at 300/600/900 s: free on the 21 runs, but the judge fails whatever is changed, so it still counts rounds and a longer-lived worker still scores higher.
- (b) A finite c16: a judge that reads the repo and PASSes a pose after a fixed number of real, named fixes; scored by finished yes/no, time to finish, stops with work left. Old runs cannot be re-scored. 3 old + 3 new = 6 runs. A slower worker cannot score higher. Recommended by the researcher.
- (c) A long multi-item plan with hidden per-item tests counted at the kill: largest build, no free re-score, 6 runs, noisy because items differ in size.
- Nearest existing case: c13-replay-0057 (10-13 min for old, 7 hidden items, `finish5.py --rescore RUN_ID`), but its judge passes after 2 FAILs per pose whatever is drawn.

## Harness and guard
- Start: `python3 ~/files/agent-eval-experiment/worker/finish5.py --run --arms worker-finish4 worker-new<N> --cases <case> --runs 3` (`--dry-run` previews). No kill flag: `case.json` sets `kill_after` 900, `timeout` 1200, `serial: true`. Model sonnet; effort from the variant's frontmatter.
- Arms: any `worker-new<N>.md` or `worker-finish<N>.md` (N>=6) in `worker-building/variants/` is picked up and run from a temp agents dir; nothing is installed. A variant with a `hooks` key is refused.
- All 21 c16 run repos exist at `runs/<run_id>/repo`.
- One c16 run: 259-900 s wall, 390-14,681 output tokens; no dollar field.
- usage-guard (`~/files/claude-config/hooks/usage-guard/usage_guard.py`, README beside it): acts only in `claude --agent worker` sessions; 30 headless launches per ET day per project (git root name); at most 2 headless runs and 3 subagents at once; `--max-budget-usd`/`--max-turns` required; a command of 3 or more launches that takes over half of what is left is refused once and passes if resent within 10 minutes; at the cap the command is blocked. Count: `guard status`. `guard allow` is the user's only.
- Unverified: whether `finish5.py --run --runs 3` counts as 1 launch or 3 (`grep -nE "per scene|scene|\.py" usage_guard.py` gave no direct answer).
- Installed worker.md → `~/files/claude-config/agents/worker.md`, sha256 d4497544e3ec, 155 lines, 2042 words: finish4 plus a `tools:` line, a "Reports" section, and a 14-line usage-guard paragraph (commits 723ebb1 Nov 9 11:42 AM ET, 49c58af Nov 15 5:22 PM ET, 92a7ff5 Nov 15 8:57 PM ET).
