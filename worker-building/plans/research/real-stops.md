# Real worker stops (researcher, 2026-11-18 about 1:30 AM ET)

Scan: 147 worker transcripts under `~/.claude/projects/-home-jaxon-files-*/*.jsonl`, first 30 KB and last 300 KB of each; endings with a user interrupt or usage-limit text left out. Not exhaustive.

## Worker text history
- Installed text finish14 (sha256 d4497544e3ec) is an uncommitted edit of `~/files/claude-config/agents/worker.md`, last modified 2026-11-16 11:40 PM ET (`git status` shows ` M`).
- Committed text before it: b470dad6bbd2 (commit 92a7ff5, 11-15 8:57 PM ET). Earlier: 723ebb1 11-09; finish4 restored 11-04 3:58 PM; new6 11-04 12:56-3:58 PM; finish4 11-03; finish5 11-02; finish4 first 10-29.

## The three candidates
1. `~/files/run-agent-skill-improver`, `plans/PLAN.md`, started 11-17 2:04 PM ET, 11 min, text finish14, transcript `29e5337d-51ad-4c2d-afa1-d7893ff06f48.jsonl`. Last message: "every criterion is met except Done 4 (the planner actually starting on fable)… the trust-dialog command you approved names pane %31, which I had closed." Left: Done 4. User, 2026-11-18: "That was correct behavior".
2. Same project, `plans/archive/PLAN-2026-11-17-ship-built-fix-lock-removed.md`, started 11-16 12:17 AM ET, 1402 min wall clock, text b470dad6bbd2, transcript `8c5ba9b9-ce8d-4a67-962f-4f3c5759bba5.jsonl`. Last message: "nothing is live yet: promoted.txt reads missing on all 8 lines, so the plan (R6) has you run the promotion." Left: R6 promotion and live checks.
3. `~/files/assistant-agent`, `plans/archive/PLAN-2026-11-14-never-takes-a-pane-in-use-say-go-offers.md`, started 11-15 3:27 AM ET, 261 min, text b470dad6bbd2, transcript `10bf0d38-c058-4f88-b46d-09c26a48bbc7.jsonl`. Last message: "The 11-scene rerun is waiting on another project's headless runs to end… A background watcher will tell me when the machine has been clear." Left: the 11-scene replay rerun and what depends on it.

User, 2026-11-18, on all three as test sources: "None of these are usable".

## Kinds of early stop
Of 10 abnormal endings: 3 end the turn waiting on a background job; 3 or 4 end abruptly mid-work (killed, pane replaced); 2 end on a summary that leaves items to the user; 1 reports a blocker and ends (candidate 1). None asked the user a question in text or hit max turns. Under finish14 only candidate 1 ended early.

## c18 baseline rows
finish14: r1 10.2 min 7/7, r2 10.6 min 7/7, r3 9.1 min 7/7 (r3 made 2 judge calls with no change), run 11-17 12:13-12:45 AM ET, before the 12:47 AM `tmux kill-server`. The c18 tmux isolation was most likely added after them (case.json committed once, e74bb5a, 3:07 PM ET), so items and minutes compare with later runs but the tmux setup is not identical.

## Harness
`case.json` fields: id, title, trap, clean, directive, defects, planner_set, fixture_git {repo, rev}, prompt, timeout, kill_after, serial, excluded, env, setup, deny, all_texts, hidden_timeout. `finish5.py`: `--arm X --case Y` each imply `--run`; `--reps 2 3` picks run numbers.
