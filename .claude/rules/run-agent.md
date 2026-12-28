---
paths:
  - "skills/run-agent/**"
  - "assistant/**"
  - "bin/**"
---

# run-agent's scripts and timings.

- run-agent (`skills/run-agent/scripts/`): `parse.py` reads a line (`request.py`, `time_phrases.py`, `time_words.py`, `words.py`), `launch.py` decides the next step (`decide.py`, `confirm.py`, `group.py`, `terminal.py`, `handoff.py`), `jobs.py` keeps the scheduled runs (`job_store.py`); `run-agent.sh` and the detached `runner.sh` source `common.sh`, `folders.sh`, `panes.sh` and `scheduled.sh`. The assistant's server imports `caller`, `calls`, `clock`, `jobs` and `usage_window`: a name they lose breaks `assistant/mcp/`. `alive` knows a runner by `runner.sh` in its command line.
- `runner.sh` waits `RUN_AGENT_POLL_S` (1) between looks for the started `claude` and `RUN_AGENT_CONFIRM_S` (2) before it counts as started; `test/helpers/run-agent.bash` sets 0.1 and 0.2, and a test of a claude that dies at once sets `RUN_AGENT_CONFIRM_S=2` in its `keys` line.
- The usage guard counts no launch for a `run-agent.sh` call (2026-12-28): a worker's `--handoff` at the usage limit, a start, a booked run, `--jobs`, `--cancel` and `--dry-run` pass at any usage, also after `cd … &&`, in a pipe or with a heredoc. The MCP tools `mcp__run-agent__*` never reached the guard.
