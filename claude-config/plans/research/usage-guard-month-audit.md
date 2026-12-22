# Usage guard audit, 2026-11-20 to 2026-12-20
Answers: how well the usage guard reduced wasteful worker token use over the last month, block and allow counts by rule and project, which blocks stopped real waste, worker tokens per week, when each rule came in.

Researched 2026-12-20, 3:54-3:57 PM ET, tier `repo`. Scripts: /tmp/claude-1000/s/717220657436/scratchpad/an.py, use.py, nxt.py, deep.py, more.py.

## Coverage
`~/.cache/claude-guard/log`: 460 lines from 2026-11-09; none from 11-20 to 12-04 (one worker session on 11-30). The month is in practice 12-05 to 12-20. Transcripts in `~/.claude/projects/` reach back only to 2026-11-30 (older ones deleted). The only pre-guard token record is `~/.cache/claude-guard/slay-the-spire-advisor/2026-10-29.usage.json`; it is the only saved `usage.json`. No earlier guard audit exists (`plans/audit/` holds two autopilot audits).

## Counts 11-20 to 12-20
326 lines: 271 ALLOW, 48 BLOCK, 7 UNLOCK, 0 RECOUNT. BLOCK by rule: guard state 34, budget flags 9, daily cap 3, big run 1, parallel 1, subagents at once 0, repeat subagent 0.
By project (ALLOW/BLOCK/UNLOCK): claude-config 73/37/1; deadlock-street-brawl-mod 94/3/2; terminal-pet 95/3/3; run-agent-skill-improver 5/2/0; rag-investigation 3/2/0; ai-sandbox 0/1/0; deadlock-street-brawl-helper 1/0/0; jaxon 0/0/1.
Days at 30/30 or more: terminal-pet 12-11 (peak 52; unlocks 4:17 PM, 5:58 PM, 10:22 PM for 10 h; cap blocks 8:18, 8:22 PM); deadlock-street-brawl-mod 12-17 (peak 69 under an 8 h unlock from 12-16 10:21 PM); claude-config 12-19 (cap block 8:17 PM, unlock 11:46 PM, peak 35). Every count over 30 came during a user unlock.

## Launches counted per week
11-09: assistant-agent 165 (121 miscounts per guard-round2.md), planner-building 14. 11-16: 14. 11-30: 3. 12-07: terminal-pet 95, claude-config 23, deadlock-mod 7, others 9. 12-14: deadlock-mod 125, claude-config 72, terminal-pet 17.

## Tokens per week (transcripts, deduplicated by message id)
Worker main sessions: 11-30 0.93M output / 105M input; 12-07 13.40M / 1,378M; 12-14 6.37M / 661M. Worker subagents: 0.18M output (12-07), 0.01M (12-14); 9 Agent calls in the month. Plain headless sessions: 0.44M output over three weeks (not tied to a worker). Pre-guard Spire 10-29: subagents (Opus) 0.82M output / 95M input; headless Opus 0.25M / 12M; main about 0.66M output.

## Rule history
ff8b14d (11-09) hook, guard command, all README rules; 49c58af (11-15) report-writer kept on Opus; 92a7ff5 (11-15) blocks end with a smaller command, count shown, text-only commands count 0, big-run confirm; no later change to usage_guard.py. settings.json: 3dd7538 (11-09) hooks; 01304e8 (11-21) "script missing, guard is off" fallback.

## Did it reduce waste
Subagents: yes, though little is left to block (0.19M output over three weeks, 9 Agent calls, 0 at-once/repeat blocks, against 0.82M Opus output in one pre-guard Spire day). Headless runs: no hold (125/week deadlock-mod, 95 terminal-pet; every day over 30 was unlocked; the one parallel block was a miscount). Worker main sessions (13.4M output in week 12-07) are where tokens go, and the guard neither measures nor limits them. No same-measure before/after exists. Measures that would answer it: output tokens per worker-day split main/subagent/headless, plus launches per day and unlock hours. Researcher's pick: judge the guard on worker main-session tokens per day and save a daily `usage.json` per project.

## Which blocks stopped real waste
About 40 of 48 hit reads, writes or commands that start no claude; 5 stopped a real launch, 2 of those plausibly saved money.
- Guard state, 34: 0 stopped waste; mostly read-only greps/seds of usage_guard.py, WORKER_NOTES appends quoting guard words; workers switched to Read/Edit or cut lines from notes. Wanted work blocked: test.sh edits 12-16 7:38 PM; settings.json edit 12-19 3:08 PM.
- Budget flags, 9: four were interactive `claude --agent planner|worker` tmux starts (12-05, 12-09 ×2, 12-15), three were `bash -n run-agent.sh`, `run-agent.sh --parse`, `--list` (12-19 5:10, 5:27, 5:41 PM), which start nothing; one real unbounded `claude -p` (12-12 10:20 AM), flags added.
- Daily cap, 3: terminal-pet 12-11 8:18, 8:22 PM (3 judges + a report-writer at `--max-budget-usd 12`; report written without them, user unlocked 2 h later); claude-config 12-19 8:17 PM `e2e.sh` (written, not run; the EVAL "Worth a look" item 1 says the e2e test was not repeated at 29 of 30).
- Big run, 12-16 9:25 PM: resent, ran. Parallel, 12-13 11:59 PM: `judge-loop.py status` counted as 3 runs, false.

## Rescheduling
deadlock-mod scheduled `at "5:35 AM ET"` (12-10 5:02 AM) and `at "tomorrow 10:08am ET"` (12-10 11:03 PM); no deadlock-mod block before 12-13, so not guard-caused (cause unchecked). After the cap blocks of 12-11 and 12-19 the workers wrapped up or skipped the check rather than rescheduling.
