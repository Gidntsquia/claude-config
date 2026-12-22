# Why resumed sessions turned into fresh workers (Dec 13 and Dec 20), and what Claude's process files show after a resume

Answers: what replaced the two planners the Dec 13 restore reopened; whether `claude --resume` keeps the session ID, agent and permission mode; which fields `~/.claude/sessions/<pid>.json` has after a resume; how long a resumed session takes to start; what cap a check can use.

Researched 2026-12-20, 1:30 PM ET.

## Dec 13: the two planners were replaced 17-20 s after the resume

- Resume keys typed 10:59:49 PM ET (`~/.cache/restore-sessions/20261213-225757/actions.log`). The resumed sessions' run-agent servers got SIGINT at 11:00:06 PM (claude-config) and 11:00:09 PM (terminal-pet). A new worker session 4a13011b began at 11:00:10 PM with first message ".", agent worker, low effort, banner "@worker · ~/files/terminal-pet · /rc".
- Not a scheduled job: `~/.claude/run-agent/jobs.log` has no entry for those projects between #116 and #118; #117 (another project, pane %1 of the server before the reboot) was skipped.
- Not the planners' own doing: neither transcript has a model turn after the resume; both had only called `mcp__run-agent__next`, which starts nothing.
- What the evidence points to: a `/run-agent worker "."` prompt that reached the resumed session over Remote Control. The terminal-pet planner transcript (22018d7f, line 413) has a `RemoteControlInput` record and the bridge's sequence then jumps 0 to 158. run-agent's prompt hook (`skills/run-agent/scripts/launch.py:62-71`) relaunches the pane and suppresses the prompt, so no user line is written.
- Unverified: what the input held and why the bridge delivered it on resume (a replay of the remote session's events, or a prompt queued in the phone or web app).
- The check said "no Claude prompt (pane runs bash)" because a worker started by `--relaunch` runs under run-agent's bash wrapper; the screen held a working Claude.

## Dec 20: the same pattern once more

- 7a1ac4e5 (claude-config) ended at 1:01:05 PM ET, 54 s after its resume, and a new session started in its pane at 1:01:06 PM; it is not identified.
- 1a73ad4e ended at 1:03:28 PM; its pane later held a new worker (started 1:15 PM).
- The report had already printed 4 PASS at 1:00:24 PM.

## What a resume keeps

- The session ID: e400c5ea's process file `~/.claude/sessions/2956.json` has the planned `sessionId`, `tmux` "0:@0.%1" matching the plan's pane %1, `status` "idle"; `claude agents --json` lists the same ID.
- The agent and the auto mode come back without `--agent` or `--permission-mode`: after the resume the transcripts wrote `agentSetting` "worker"/"evaluator" and `permissionMode` "auto".
- The process file is deleted when the process exits (files from older versions stayed). A resumed session's file has no `agent` key and never a mode; fresh `--agent` sessions have `"agent"`.
- The transcript records both in metadata lines: `{"type":"agent-setting","agentSetting":"<agent>"}` and `{"type":"permission-mode","permissionMode":"<mode>"}`.
- The report's "agent" text is the session's name, not its agent setting.

## Timing

- The process started under 1 s after the keys (keys 1:00:11 PM, `startedAt` 1:00:11.769 PM); all three sessions had their MCP servers connected within 2.4 s.
- Unverified: the time to the first `status: idle` (`statusUpdatedAt` had been overwritten).

## What this supports

- A check that polls `~/.claude/sessions/*.json` for the planned session ID in the planned pane is sound; accept `idle` or `waiting`; "no file with this ID" is a failure only after the cap.
- Recommended caps: poll every 0.5 s for up to 15 s for the file, then look again 30 s after the keys, because the known replacements came at 17 to 54 s.
- When the pane holds a different session ID, the report can name it ("replaced by <name>") where it now says "pane runs bash".
