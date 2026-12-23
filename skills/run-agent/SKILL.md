---
name: run-agent
description: Replace the current claude session (or open a brand-new tmux window, `split` / `window`; several runs joined by `+` share one new tiled window) with a new one running a chosen agent (helper, planner, worker, evaluator or a built-in) in the same tmux pane, now or at a time (`at 9pm`, `in 2h`, `after window` = when the 5-hour usage window resets, `until <time>` to cap the wait), in this directory or another one (`in <dir>`, created if missing). Loose phone typing is fine: `fable low effort`, `model=opus`, em-dash flags, typos. A run starts at once (pane replaced, scheduled, or window opened) with no question unless `confirm` is typed, which asks first. `jobs` lists scheduled runs, `cancel` drops one. User-invoked only.
argument-hint: <agent> ["prompt"] [in <dir>] [model/effort/claude flags...] [at <time> | in <delay> | after window [until <time>]] [split|window] [dry] [confirm] [+ <another run>...] | jobs | cancel [id]
---

# /run-agent

Normally this skill never reaches a model: the `UserPromptExpansion` hook in `settings.json` (matcher `run-agent`)
runs `run-agent.sh --relaunch` on the typed words itself and shows its output. You are reading this only because the
hook did not run (older settings, hook disabled): then run exactly one Bash call and then stop. Do not parse, reason about or confirm anything yourself: a clean
parse runs, schedules or opens its window at once; the script hands the questions it cannot answer (`confirm` typed, an
unplaceable word, no agent named, a folder to create, which job to cancel) to a short haiku session (`claude --model
haiku --effort low`) that asks, then runs or schedules.

```
~/.claude/skills/run-agent/scripts/run-agent.sh --relaunch '<raw $ARGUMENTS>'
```

Single-quote the arguments (escape `'` as `'\''`, keep newlines). Relay its output as is. Exit 0 means this pane
now runs the agent (or the confirm step when there was a question, or a new tmux window opened) or the script answered
itself (`jobs`, `cancel`, `dry`, `scheduled #N`, errors); exit 1 = not inside tmux, relay the `run-agent ...` line to type by hand; exit 2 = relay the message.

Forms: `<agent> ["prompt"] [in <dir>] [split|window] [model/effort words] [at <time> | in <delay> | after window
[until <time>]] [dry] [confirm]`, `jobs`, `cancel [id]`. `split` and `window` both open a brand-new tmux window and
this session keeps going; without them the pane is replaced. A launch never adds a pane to an existing window.
Runs joined by a lone `+` (`planner "Plan A" in ~/a + planner "Plan B" in ~/b + ...`) start together, at once, in
one new window tiled (four = 2x2), each in its own folder. Everything starts without asking; `confirm` (or
`--confirm`) anywhere outside the quotes asks first (a `+` group is asked about once). The old `force`/`now`/`go`/`!`
words are no longer special: `now` means at once, the rest are asked about like any unplaced word.

Time words resolve in `parse.py` without a model: `at 9pm`, `in 2h`, `in 2 hours 10 min`, `tomorrow [at] 1am`,
`1am tomorrow`, `tonight` / `this evening` (7 PM), `today at 5pm`, `noon`, `midnight`, a weekday name (the next one),
`after window`, `N h|min before|after the window` (or `… the current window`, `… window ends/resets`), `N h before|after
<clock>`. `jobs` shows each run's time and runner state (`sleeping (pid N)`, `dead`, `errored: <last log line>`,
`waiting: no pane`). When the parser cannot place a time word the haiku confirm step reads it (it is told the current
ET time and the window reset) and hands `--step '<words> | time: at <clock>'` back; it never asks the user when the
window ends. The window reset comes from the usage API; when that fails (429, no network) the last live answer, then an
estimate from session transcripts, then now + 5 h stand in, labelled, so a window-relative time always schedules. From an agent session (worker, evaluator, planner, helper) `split`, `window` and `+` are answered
`ignored: agents replace their own pane`: an agent only ever replaces its own pane, now or at the scheduled time; if
that pane is gone at fire time the run waits (`jobs.log`: `waiting: no pane`) until a human `/run-agent` or `run-agent`
call on that tmux server opens it in a new window.

(Also: `S --parse '<raw>'` prints the parse as JSON; `S --handoff <agent> ["prompt"] [-- flags]` is the worker's
usage-limit handoff; `S --next <agent> ["prompt"]` prints an agent's closing next step in two lines (short sentence,
then the `/run-agent` line; no model/effort for any agent); `bin/run-agent` is the same skill as a shell command.)

Start folder, on every path (the MCP `run` tool now and with `at`, `run-agent.sh`, `/run-agent` and its confirm step,
`--handoff`, a waiting job's relaunch, a new window; `scripts/startdir.py`): a folder named in the call (`in <dir>`,
`--cwd`, the tool's `dir`) as named; else the nearest folder at or above the caller's folder that holds `plans/` (from
inside `plans/`, its parent), never `~/files` or above; else the git root, unless that is `~/files` or `~`; else the
caller's folder. The session is named `<agent>: <that folder's name>`, a scheduled job stores the folder when it is
booked, and a handoff writes its note there. A handoff sets up nothing (no `git init`, no ignore rules: the worker
makes the repo and its `.gitignore` at its start). In a repo it commits only the changes to files git already tracks,
outside `plans/`, under `WIP: stopped at usage limit — <In-progress line>` cut to 72 characters (the whole line opens
the body); new files stay uncommitted and are named after ` — left uncommitted: ` on the `Commit:` line (first 10,
then `and <n> more`) and on the note's `Left uncommitted (new files):` line. With no repo, or a git root of `~/files`
or `~`, it prints `Commit: no git (the worker makes the repo at its start)`. When it is not the caller's folder, the confirm, `running:` and `scheduled #N:` lines end
`started in <folder> (you were in <caller folder>)`, both relative to `~/files`.

Before every start (now, scheduled, a new window, the confirm session) run-agent marks the start folder trusted in
`~/.claude.json` (`hasTrustDialogAccepted` on its git root, or the folder outside a repo or when that root is `~/files`
or above; `scripts/trust.py`), so the
new session never waits at the "Quick safety check" trust dialog. When it cannot (no file, invalid JSON, the key gone
after two writes) it prints `trust not saved: <folder>` on stderr and starts anyway.

MCP tools (server `run-agent`, `mcp/server.py`, registered for every session with `claude mcp add --transport stdio
--scope user run-agent -- ~/.claude/skills/run-agent/mcp/server.py`): an agent calls these instead of typing the Bash
form, because the allow rule `mcp__run-agent__*` settles the call before the auto-mode classifier reads it.
`mcp__run-agent__run` (agent, prompt, dir, model, effort, at, dry) without `at` = `S <agent> "<prompt>"`: starts
the agent now in the calling pane and returns the `running: …` line (outside tmux `not started: not in tmux`); with
`at` = a typed `/run-agent` line, which schedules it; `mcp__run-agent__next` (agent, prompt) = `S --next`, printing
only; `mcp__run-agent__handoff` (prompt, done, in_progress, next, model, effort) = `S --handoff`;
`mcp__run-agent__jobs` = `S --jobs`; `mcp__run-agent__cancel` (id) = `S --cancel`. Each acts on the calling session's own tmux pane. The Bash
forms stay allowed as the fallback when the server is not connected.

## Gotchas

- run-agent (`skills/run-agent/scripts/`): `parse.py` reads a line (`request.py`, `time_phrases.py`, `time_words.py`, `words.py`), `launch.py` decides the next step (`decide.py`, `confirm.py`, `group.py`, `terminal.py`, `handoff.py`), `jobs.py` keeps the scheduled runs (`job_store.py`); `run-agent.sh` and the detached `runner.sh` source `common.sh`, `folders.sh`, `panes.sh` and `scheduled.sh`. The assistant's server imports `caller`, `calls`, `clock`, `jobs` and `usage_window`: a name they lose breaks `assistant/mcp/`. `alive` knows a runner by `runner.sh` in its command line.
- `runner.sh` waits `RUN_AGENT_POLL_S` (1) between looks for the started `claude` and `RUN_AGENT_CONFIRM_S` (2) before it counts as started; `test/helpers/run-agent.bash` sets 0.1 and 0.2, and a test of a claude that dies at once sets `RUN_AGENT_CONFIRM_S=2` in its `keys` line.
