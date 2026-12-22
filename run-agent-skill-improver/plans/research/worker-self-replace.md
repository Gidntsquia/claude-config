# Worker replaced its own pane, 2026-11-15

Researched 5:09–5:10 PM ET on 2026-11-15 from the session transcripts and the files on disk. All times US Eastern.

## What happened

- Worker session: `~/.claude/projects/-home-jaxon-files-run-agent-skill-improver/d557380e-b525-445b-baf7-66d584654498.jsonl` (agent worker, model fable), 4:39:32 PM to 4:44:35 PM.
- It was on R3 of the old plan: adding the `next` tool to the dev MCP server, writing a stdio client, and unit-testing the tools "with no tmux pane".
- The fatal call was a Bash call (tool_use uuid `0434a6e7`, 4:44:26 PM), outside any `tmux -L run-agent-dev-test` command. Its last line:

      env -u TMUX -u TMUX_PANE RUN_AGENT_HOME=$S/rah-unit python3 ~/files/claude-config/skills/run-agent-dev/proof/mcpclient.py ~/files/claude-config/skills/run-agent-dev/mcp/server.py jobs '{}' next '{"agent":"evaluator","prompt":"."}' next '{"agent":"worker","prompt":".","run":true}' schedule '{...,"dry":true}'

- The third call, `next` with `run:true`, answered `running in 2 s: /run-agent worker "." (pane %2 is replaced)` (transcript line 243, 4:44:35 PM). Pane %2 was the worker's own pane.
- What took over: a new `claude --agent worker "."` session (sonnet), transcript `7fd3890c-cffe-4524-beaa-eb8662066bbd.jsonl` in the same folder, 4:44:41 PM to 4:48:43 PM, 45 assistant turns. It re-read the plan, started background replays ("6 of 14 sessions done") and was probing run-agent CLI forms when its log ends.
- Nothing before the fatal call touched production (pattern grep over every Bash command in the transcript; likely, not certain).

## Mechanism

- `env -u TMUX -u TMUX_PANE` cleared only the server's own environment.
- `skills/run-agent-dev/mcp/server.py` lines 41–52: `_env()` calls `claude_environ()` and copies `TMUX`, `TMUX_PANE`, `PATH`, `SHELL`, `HOME` from it into every key that is empty.
- `skills/run-agent-dev/scripts/launch.py` lines 705–719: `claude_environ()` walks up the parent processes to the nearest `claude` and reads its `/proc/<pid>/environ`. The nearest `claude` was the worker, so the server got the worker's real pane.
- `server.py` line 152: `next()` checks only that `TMUX` and `TMUX_PANE` are present; line 155 starts `run-agent.sh --relaunch` detached after `sleep 2`.
- The only existing guard is `RUN_AGENT_TEST=1` (`launch.py` line 46, used at line 707), which makes `claude_environ()` return `{}`. The worker did not set it.
- `RUN_AGENT_HOME` only chooses the job store. `CLAUDE_CONFIG_DIR` is not read by this code.

## Guards considered

- (a) refuse when the target pane is the caller's own pane unless `final=true`;
- (b) never use the parent's environment when TMUX was unset on purpose;
- (c) dev copy always in test mode, and refuse any tmux socket other than `run-agent-dev-test`;
- (d) `run` defaults to a dry run;
- (e) pin the socket with an env variable.

Researcher's pick: (c), because it reuses the `RUN_AGENT_TEST` branch (about two lines) and closes every route from the dev copy. The user chose (c) alone: "Dev copy locked to test server".

## Inventory

State on disk at 5:09 PM, clone `~/files/claude-config`, HEAD `880d276`, nothing committed by either worker.

- First worker (before 4:44:41 PM): `plans/data/replay/cmd-1.txt` … `cmd-7.txt` and `index.csv` (4:43 PM); under `skills/run-agent-dev/`: `SKILL.md`, `scripts/*`, `proof/extract.py`, `proof/mcpclient.py`, `run-agent-revive.service`, `mcp/server.py` (4:43–4:44 PM; defines `schedule`, `cancel`, `jobs`, `handoff`, `next`). `mcp/mcp.json` exists and points at `~/.claude/skills/run-agent-dev/mcp/server.py`.
- Takeover worker (after 4:44:41 PM): `plans/data/replay/mcp-1.txt` … `mcp-7.txt` (4:46 PM), `apply_agents.py` (4:48 PM, never run), partial replay output; tmux session `rp` in the private server (created 4:46 PM, one bash pane in `plans/data/replay`); a scratch copy of planner-building under `/tmp/claude-1000/…7fd3890c…-scratchpad-pb-planner-building`.
- Not present: `results.csv`, `matrix.csv`, chain captures, `promote.sh`, `skills/run-agent/mcp/`.
- Production unchanged: no `mcp__` rule in `permissions.allow`; `autoMode.allow` absent; `claude mcp list` shows no servers; no agent `tools:` line has `mcp__run-agent__*`.
- Production `run-agent.sh --jobs`: "no scheduled runs".
- 11 tracked files modified and uncommitted (mtime 4:45 PM; the user says they are the user's): `CHANGELOG.md`, `agents/worker.md`, `demos/guard/demo2.sh`, `hooks/usage-guard/{README.md,test.sh,usage_guard.py}`, `skills/run-agent/scripts/{launch.py,run-agent.sh,runner.sh,test.sh}`, and `ledger.jsonl` (3:04 PM). Untracked: `skills/run-agent-dev/`, `bin/run-agent-dev`.
- `plans/WORKER_NOTES.md` was not updated by either worker (mtime 11-03).

## autoMode.allow entry

Text for requirement 11, as agreed in the earlier plan:

"Running the user's own run-agent tool (run-agent.sh, `run-agent`, launch.py, jobs.py, the run-agent MCP server) with any flags, alone or inside a compound command: starting, scheduling, handing off, listing or cancelling Claude Code agent sessions in tmux panes, including an agent scheduling its own successor and cancelling jobs it did not create."

## Command-shape matrix

For requirement 16. Shapes: `~` path, absolute path, `"$HOME"` path, relative after `cd`, `bash` wrapper, `run-agent`, `python3 launch.py`, `python3 jobs.py`, `cd proj && …`, `…; git status`, `… 2>&1 | head -20`, heredoc then call, MCP tool. Actions: next, handoff, jobs, cancel of a foreign job, schedule.
