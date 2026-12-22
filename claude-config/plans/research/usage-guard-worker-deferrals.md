# What workers do at the usage guard's cap
Answers: do workers reschedule to the next day after a usage-guard block, why, what worker.md and the guard texts tell them, which cheaper paths existed, how to make workers plan cheaper checks before the cap.

Researched 2026-12-20, 3:57 PM ET, tier `repo`. Scripts: /tmp/claude-1000/s/717220657436/scratchpad/scan2.py, scan3.py.

## Bookings after a block
603 transcripts changed in the last 31 days; 19 sessions had a launch block or the 20/25 warning (claude-config 9, deadlock-street-brawl-mod 4, terminal-pet 2, run-agent-skill-improver 2). Booked relaunches after a block with no account usage limit first: 0. Every `--handoff`/`after window` booking followed `[Usage limit reached`. Fixed-time relaunches (#104 "5:35 AM", #109 "tomorrow 10:08am", #125 "in 455 min") had no guard event; they waited on data fetches (#83, #84, #117 unchecked). At the cap workers either end with a not-done report until the user lifts the guard (4 cases) or wait in the session until midnight (1 case). The guard-state line fired 121 times in transcripts (repeats included), even on reads.

## Cases
1. claude-config `2a09276c`, Dec 19: opened at 21/30; a "fresh reader" `claude` per part 2-10; 30/30 by 8:40 PM; wrote `## Waiting — 8:41 PM ET` ("The readers wait for midnight ET ... This same session sleeps until 12:01 AM ET"), the worker.md waiting-rule format. Cheaper: one reader over parts 7-10, or a launch plan at start (9 left for 9 parts).
2. terminal-pet `a4f69c54`, Dec 11: judged loop, 3 candidates each judged by its own claude; warnings at 20 and 27; "today's launch cap ends the rounds after this one"; stopped after round 4, not done; user: "I gave you more guard usage". Cheaper: fewer candidates/judges per round, decided at 20/30; nothing names that.
3. terminal-pet `559ace9c`, Dec 11: "43/30 ... 0 left today: use checks that start no claude"; report-writer launch blocked too; run ended after round 7; user lifted "until 8am". A report written in-session would have saved a launch.
4. deadlock `dc80d13d`, Dec 16: "two steps the launch cap had stopped"; after "I lifted the guard for 8 hrs" one was `judge-loop.py page`, which starts no claude (every command naming `judge-loop.py` counts, AGENTS.md).
5. deadlock `f635b8cd`, Dec 17: "One round left in today's launch budget"; stopped at 6.89 ms vs 5.3 ms target; earlier run's rounds 1-6 stopped at the cap, after a 4 h lift rounds 7-16 reached 5.28 (`deadlock-street-brawl-mod/plans/archive/WORKER_NOTES-0523.md:16,30`).

## worker.md today
Lines 102-114 guard paragraph; :105 "is final for that command: do not reword it, wrap it in a script, schedule it for later or look for another route to the same launch" (bans scheduling the blocked command only); :106-111 "spend them by plan ... redesign the check for fewer launches ... the cap is not lifted for you and you do not ask for that". Lines 145-150 waiting rule: "When every unmet criterion only needs time ..." → `mcp__run-agent__run` with `at`, `## Waiting`; nothing excludes the daily cap. Lines 152-169 handoff only on `[Usage limit reached;`.

## Guard texts (usage_guard.py)
Daily cap :347-351 "N/30 headless launches used today for <proj>; this adds K. M left today: Run: <smaller cmd> | start at most M more, one at a time | use checks that start no claude". Parallel :336-346. Big command :372. Subagent at cap :514-515 "0 left today: do the work in this session and use checks that start no claude". Warning at 20 and 25 (MARKS :39, text :268) "plan the remaining checks to fit". `smaller()` (:288) only for a script that takes `-j`. Every text says "today"; none says the cap is not a usage limit to wait out; none says to schedule.

## run-agent
Knows nothing of the guard. `handoff.py` (:25 `AFTER_WINDOW`) and the MCP `handoff` tool book for the 5-hour window reset without checking a `[Usage limit reached` message came first. The guard's matchers (`Bash|Monitor`, `Agent`, `Edit|Write|NotebookEdit`) do not see `mcp__run-agent__run`/`handoff`.

## Why, and what would help
Push factors: (1) worker.md:145 "only needs time" fits a cap that resets at midnight; (2) :105 bans scheduling only the blocked command; (3) "M left today" frames the cap as an allowance to wait out; (4) cheaper options named only as fewer scenes / no-claude checks / `-j`; nothing names one session for several items, fewer candidates per round, or a stand-in claude; judged-loop plans set no launches per round; other sessions' launches can start a worker at 21/30.
Approaches: (a) a launch plan at session start written to WORKER_NOTES before the first launch (cases 1, 2, 5); (b) earlier pre-launch estimate (today only the 3+-launch half-of-left turn-back); (c) block and warning texts naming concrete cheaper forms; (d) one sentence that the cap is not a usage limit and is not waited out, with what to do instead; (e) stop counting `judge-loop.py page/status`. Earlier practice (worker-building agent-definition-practices R4, R6, R13): rewrite the line that allows the stop rather than adding a rule, give the reason, say what to do instead, enforce in hooks; worker-stop-0515: a plan should not depend on waiting. Researcher's pick: (a)+(d) in worker.md, (c) in the guard texts, and (e); rewrite worker.md:145 to exclude the cap from "needs time".
