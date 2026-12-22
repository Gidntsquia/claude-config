# Research: why run-agent did not start a worker on Opus at max effort (2026-12-09, 7:17–7:19 PM ET)

The researcher read the rag-investigation session logs, the run-agent code in `/home/jaxon/files/claude-config` and `claude --help`. All times are ET.

## Session log findings
Logs: `~/.claude/projects/-home-jaxon-files-rag-investigation/`.
- `055ca220-2bc7-40be-b684-36c5f82965d4.jsonl` (haiku confirm session). At 6:45 PM it returned `scheduled #90 … --effort max --name "worker: rag-investigation (sonnet)" (sonnet, default) at 10:50 PM`. At 7:13 PM the user wrote "Run it on opus max", and the agent called `mcp__run-agent__cancel {"id":90}`, which returned `#90 cancelled`.
- `a3affbde-855e-49cf-8a7e-e3fa9853daf2.jsonl`, line 18, 7:13:27 PM. The agent ran Bash `run-agent.sh --step 'worker "." in /home/jaxon/files/rag-investigation claude-opus-5-5 max at 10:50 PM | time: at 10:50 PM'`. It returned `scheduled #91: … --effort max --name "worker: rag-investigation (sonnet)" (sonnet, default)`, with no `--model`.
- Same file, line 29, 7:13:45 PM. The user wrote "Start it now, and use opus on max". No tool call from that turn is logged, and the pane was replaced.
- `c83bdb66-283d-4a44-a230-90c6e1ad736e.jsonl`, 7:13:50 PM. A worker started in pane %7 as "worker: rag-investigation (claude-opus-5-5)". Its requests carry model `claude-opus-5-5` and `output_config` effort `max`. Its `mcp__run-agent__jobs` call showed #91 still pending for 10:50 PM on sonnet at max effort. Jobs #88 and #89 (6:43–6:44 PM) were missing the model the same way (`~/.claude/run-agent/jobs.log`).
- #91 was cancelled by the planner at 7:22 PM, at the user's request.

## Why the start failed
The agent wrote the model as the full id `claude-opus-5-5`. `scripts/parse.py` knows only the aliases (lines 30–31, 656–669), so it left the id as an unplaced word. The confirm answer carried `| time:`, so `scripts/launch.py:384-394` removed every unplaced word matching `TIMEY_RE`, and that pattern matches any digit (`launch.py:359`). The model was dropped without any message. `max` is in the effort list, so the effort survived. As a result, #88–#91 were booked on Sonnet with max effort. Neither `opus` nor `max` caused the failure.

## Start paths
- MCP `run` without `at` passes `-- --model X --effort Y` as real flags (`mcp/server.py:94-96`).
- MCP `run` with `at` adds model and effort as loose words to a `--relaunch` line, so the word parser decides what they are (`mcp/server.py:101-112`).
- `next` deliberately passes no model or effort (`scripts/launch.py:741`; `SKILL.md:46`).
- `run-agent.sh` takes claude flags after `--`, and reads `--model`/`-m`/`--model=` only to build the session name (`scripts/run-agent.sh:396-412`).
- `runner.sh` replays the stored argv unchanged (`scripts/runner.sh:91`).
- `agents/worker.md:134-149` tells the worker to pass its own model and effort when it relaunches itself. The worker's defaults are sonnet/medium (`agents/worker.md:4-5`).

## Word parser
- Allowed words: models `fable`, `opus`, `sonnet`, `haiku`; efforts `low`, `medium`, `high`, `xhigh`, `max` (`scripts/parse.py:30-31`).
- Model words are found at `parse.py:656-669` and corrected to the nearest allowed word at `parse.py:405-411`. Full model ids are not recognised.
- The `time:` answer drops every unplaced word that contains a digit (`launch.py:359` `TIMEY_RE` `\d`, `launch.py:384-394`).
- Claude Code 2.1.341: `--effort` accepts `low`, `medium`, `high`, `xhigh` and `max`, and `--model` takes an alias (`fable`, `opus`, `sonnet`) or a full model name (`claude --version; claude --help`, 7:17 PM).

## Observing a session
- The model is in the session jsonl as `"model"` on assistant messages and API request params. It is also in the `custom-title`/`agent-name` "(model)" suffix.
- The effort is in the jsonl as `"output_config":{"effort":"max"}` (32 times in c83bdb66).
- Both also appear in the process args (`pgrep -af "claude --agent"`, `/proc/<pid>/cmdline`). For scheduled runs they are also in the job's stored argv (`jobs/<id>.json`) and in `jobs.log`.

## Tests
Existing tests: `run-agent-words.bats:17` (model, effort and other flags become the launch's flags), `run-agent-targets-quick.bats:71` (the next step carries no model or effort), `run-agent-step-quick.bats:74,81` (default model named; a typed model shown as typed), `run-agent-env.bats:89` (the scheduled line names the agent's default model). No test uses a full model id, and none combines a model word with a `time:` answer.

## Repo state
`/home/jaxon/files/claude-config` is on `main`, 58 commits ahead of `origin/main`. Four files under `skills/weekly-roundup/` are modified and uncommitted (`SKILL.md`, `gather_data.py`, `project_colors.json`, `state.json`) (`git status -sb`, 7:17 PM).
