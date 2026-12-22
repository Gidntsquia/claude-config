# Why the worker stopped midway on Dec 15 and rescheduled, and how a plan avoids it

Answers: why did the worker stop in the middle and schedule itself for the next day, who cancelled it, how fast the drafts fetch really is, do background tasks survive a session, what can stop a multi-hour loop run and what the plan should say.

Researched Dec 15, 5:25 PM ET. Sources: worker session transcript `8bd9ae2c` under `~/.claude/projects/-home-jaxon-files-deadlock-street-brawl-mod/`, `build/train/drafts/fetch.log`, `~/.claude/run-agent/done/125.json`, `/home/jaxon/files/claude-config/agents/worker.md`.

## What happened

- 3:13 PM ET: the worker started. 3:15 PM: it started the new-window fetch as a background task.
- 3:20 to 4:18 PM: the fetch's ranking phase sat on HTTP 429 from the API's 65,000-an-hour quota. About an hour lost before any demo. Demo queries began 4:22 PM.
- 4:37 PM: every other criterion was built, and the plan's R3 ("`drafts:fetch` takes up to 1,500 demos") and R5 depended on the fetch. `worker.md:142-147` says that when every unmet criterion only needs time, the worker schedules itself again and ends. It booked job #125 for 12:12 AM ET Dec 16.
- Its estimate was wrong: it read "40 of 2000 worked through" as 40 of 1,500 demos at about 195 an hour. The real end at the observed rate was about 6:45 AM ET.
- 4:52 PM: the user typed "No waiting. Do what you can now". The worker cancelled #125 and stopped the fetch itself, then wrote the 52 cached matches to `drafts-new.jsonl.gz`.
- 5:13 PM: this planner run replaced the worker's pane, which killed the worker and its background task (the 0.5.15 before-calls). `calls:proof` was left unmet and `data/fit-table.json` modified and uncommitted.

## Cause

The plan made a criterion depend on data that takes hours to arrive. No line in `worker.md` lets a plan switch the waiting rule off; it fires only when an unmet criterion needs time.

## Fetch rate

- Limiter ceiling about 194 queries an hour (`read-match.ts:253-259`). Achieved: about 130 an hour, 80% with a demo, about 104 usable matches an hour.
- 300 usable matches: about 2 h 55 min. 1,500: about 14 h 25 min, barely reachable from the 2,000-match order.
- `order.json` exists now, so a restart skips the ranking hour.

## Background tasks

- A background task of a `claude --agent` session dies when run-agent replaces the pane (`tmux respawn-pane -k`, `run-agent.sh:573`). Only a detached process (`setsid nohup`) survives.

## Ways to avoid the midway stop

1. The plan depends on no new data: it uses the 52 matches in `drafts-new.jsonl.gz` as they are. Recommended.
2. The fetch runs detached with `SBH_DEADLINE` before the worker starts and the plan reads what has arrived.
3. A time-boxed fetch inside the run: 300 matches is still about 3 h and keeps the waiting rule in play.
4. Split: the loop plan now, a refit plan later once a fetch is done.

## Other things that stop a multi-hour loop run

- Usage limit: the worker hands off (`worker.md:149-166`) and resumes from the loop's saved state; short rounds lose less.
- Time limit: counted from `baseline`, checked only when `cand` or `round` starts, so a run overruns by up to one round. The script has no round cap and no no-gain cap; the plan states them.
- 1,800 s timeout per Metric or Guard.
- CRASH: any non-zero exit of the Metric, even with a number printed.
- Pane replacement: starting a planner or evaluator in the worker's pane kills the worker.
- The 600 s foreground cap pushes long commands into background tasks that die with the session.
