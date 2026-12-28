# usage-guard

A limit on the worker agent's expensive launches that refuses one call at a time. It is a Claude Code hook: plain
Python 3 (standard library), no network, no model call. The same input always gets the same answer.

It exists because of two weeks in which a worker spent most of the weekly allowance by itself: 47 full runs of a
39-scene `claude -p` suite at `-j 4` in three days, and 63 subagents (many at once, two of them repeats) in one
week. Instructions in the worker's prompt did not stop either. A hook does: a refused command never runs.

It is not there to stop the work. A refusal ends that one call and nothing else, it comes at once (no Yes/No
prompt, nothing waits for an answer, in an attended session and a scheduled one alike), and its last line is what
passes: the smaller command where there is one, else the exact `guard allow …` line the user can type in their own
terminal. Where the guard cannot tell whether a command launches or edits (a script it cannot read, a path or a
`cd` it cannot resolve, shell text it cannot parse), the command runs.

## What it refuses

It acts only in a session started as `claude --agent worker`, and in that session's subagents. Every other
session (you, the planner, the evaluator) is untouched and nothing is logged for it.

| Rule | Refused | First line | Last line |
| :- | :- | :- | :- |
| Parallel runs | more than 2 headless `claude` runs at once: `-j N`, `xargs -P N`, `parallel -j N`, `&` in a loop, several `&`, plus runs already going | `blocked by usage-guard: 4 parallel headless claude runs (max 2). Run: bash tests/agent-replay/run.sh -j 2` | that command (in the first line), else `guard allow 2h` |
| Daily cap | more than 30 launches a day (ET) in a project; a suite counts one per scene | `… 27/30 headless launches used today for assistant-agent; this adds 39. 3 left today: the same script with 3 scenes fits. …` | `bash tests/agent-replay/run.sh -j 1 a01 a02 a03`, else `guard allow cap 30 "<why>"` |
| Real usage | with a usage reading under 10 minutes old: any new subagent or headless launch at 95% of the 5-hour window or of the week | `… 95% of the 5-hour usage window is used (status line reading, 2 min old); no new launch from 95%. It resets at 7:00 PM ET: …` | `guard allow usage 30 "<why>"` |
| Big run | 3 or more launches that take over half of what is left today: turned back once, nothing counted | `… this takes 11 of your 18 left today. Pick fewer scenes, or send the same command again to confirm.` | the same command |
| Budget flags | a headless launch without `--max-budget-usd` or `--max-turns` | `… headless claude launch lacks --max-turns. Add --max-budget-usd 0.50 --max-turns 15.` | the launch with the flags added |
| A bigger model | a direct `claude -p --model opus\|fable` (judges, report-writer and launches inside scripts keep theirs) | `… this headless claude runs on opus; the same check on a cheaper model is --model sonnet. …` | the launch with `--model sonnet` |
| No launch plan | a first launch before `## Launch plan — <time> ET` with `Total: N` is in `plans/WORKER_NOTES.md`, or N above what is left today | `… no launch plan. Before the first launch append …` | `guard allow plan 30 "<why>"` |
| Past the plan | a launch past the session's `Total` | `… launch plan is 2 and 2 are used; this adds 1. …` | `guard allow plan 30 "<why>"` |
| Subagents at once | a 4th subagent while 3 run | `… 3 subagents running (max 3); wait for one to finish. …` | `guard allow 2h` |
| Repeat subagent | a description, or a whole prompt, already dispatched today | `… "Transcribe VOD igDPMTZCnwg" was already dispatched today at 9:24 PM; reuse its output. …` | `guard allow 2h` |
| A guarded file | an Edit/Write, or a command's `>`, `tee`, `cp`, `mv`, `rm`, `sed -i`, a script, or inline python or node code that writes, aimed at the installed hook, `settings.json`, `settings.local.json` or `worker.md` | `… this command writes ~/.claude/settings.json, a guarded file. …` | `guard allow edits 30 "<why>"` |
| Guard state | a write to `~/.cache/claude-guard/`; `guard allow\|revoke\|recount\|plan` run by the worker; the hook itself run by hand with the real home (it would write the real log and count) | `blocked by usage-guard: guard state is edited by the user only …` | `guard status`, the `guard …` line for the user, or the same call under `HOME="$(mktemp -d)"` |
| Own pane | `tmux send-keys` / `paste-buffer` at the worker's own pane | `… a worker does not answer its own prompt …` | `tmux -L <server> send-keys -t <pane> <keys>` |

A first line that does not already hold the command ends `Only this call is refused: go on with the rest.` and
says whose the last line is. The log keeps the first line.

## The real usage figures

The count of 30 is a stand-in for what the account has really used, so a reading of the real figures outranks it.
`statusline.sh` saves both percentages (5-hour window and week), both reset times and the time of saving to
`~/.cache/claude-guard/usage-reading` each time Claude Code hands it the limits. The folder is guard state, so a
worker cannot write the file. The guard reads it; it fetches nothing itself.

- A reading under 10 minutes old: the daily cap, the big-run rule and the check of the launch plan against what
  is left today are off. An allowed launch answers `usage-guard: 5h 25%, week 40% (status line, 2 min ago); 31
  launches today, the 30-a-day rule is off`. At 80% of the 5-hour window or 90% of the week the answer carries a
  warning with the reset time. At 95% of either, a new subagent or headless launch is refused.
- No such reading (a `claude -p` run draws no status line, and a long tool call can outlast 10 minutes): the
  assistant's `~/.cache/assistant-agent/usage.json` is used the same way when it is under 10 minutes old.
- Neither: the rule of 30 launches a day, as before.

The at-once limits (2 headless, 3 subagents), the repeat rule, the budget flags, the model rule and the launch
plan hold in every case. `python3 hooks/usage-guard/replay_bash.py --blocked --reading 25` replays every past
stop with a reading of 25% and prints how many of the stops read as harmless and as true remain.

The user lifts one rule for a project from their own terminal: `guard allow <edits|cap|plan|model|usage> <minutes up to 120>
"<reason>"`. Reason and expiry go in the log; `guard revoke` ends them. Outside a git folder it refuses and names
the projects seen today. `guard allow 2h` without a rule lifts the at-once limits, the repeat rule and the daily
cap. `guard allow` is the user's to type: it refuses to run inside a Claude session, and the hook refuses a worker
that types it.

## What it lets through

- Reading. `grep`, `sed -n`, `cat`, `ls`, `git diff`, `git add`, `wc` after a `cd` into the state folder, and a
  python or node program that only reads a guarded file (`python3 -m json.tool ~/.claude/settings.json`,
  `python3 -c 'json.load(open(…))'`). Text that only names a guarded file passes too.
- A worktree's or another clone's copy of `hooks/usage-guard/`. It is a project file like any other: it can be
  edited, run (`python3 hooks/usage-guard/guard usage today`, `bash hooks/usage-guard/test.sh`) and read. Only the
  installed guard (the folder `~/.claude/hooks/usage-guard` points at) and `~/.cache/claude-guard/` are the guard.
- A home of the command's own. A command or script that sets `HOME` (`export HOME="$(mktemp -d)"`, `HOME=/tmp/x
  ./install.sh`) is judged against that home from there on, so a write to `<scratch>/.claude/settings.json` is not
  a guarded edit. `cd` is followed command by command in the same way.
- What it cannot read: a script that is not there or not readable, a path or `cd` that does not resolve, shell
  text that does not parse.

Counted 0: every call of the installed `run-agent.sh` (a start, a booked run, `--handoff`, `--jobs`, `--cancel`,
`--dry-run`, `--list`, `--parse`, `--next`) wherever it stands in a command (after `cd … &&`, in a pipe, with a
heredoc), so the 95% stop, the 2-at-once rule and the launch plan never refuse the chain to the next agent; a
`claude -p` in the same command is still counted and refused. Also `judge-loop.py page|status`, and `bash -n <script>` or `sh -n
<script>` wherever they stand in a command (`sed -i … run.sh; sh -n run.sh`).
An interactive `claude --agent <name>` (no `-p`) counts 1 and needs no budget flags. Warnings come at 24 and 29 of 30
and carry `plan used N of M`.
At a worker's SessionStart the hook saves the `guard usage` totals of every past day that has a launch count and no
totals yet, for each project (`<date>.usage.json`, one detached process, one day after the other), so next month's
audit has them; `cleanupPeriodDays: 3650` keeps the transcripts.

A headless launch is `claude` (by any path, or through a variable set from `command -v claude`) with `-p`,
`--print`, `--agent` or `--bg`, or a script that starts one. Scripts are read (first 200 lines) and followed three
levels down, so `run.sh` → `scene.sh` → `drive.py` is seen. `claude --version`, `-h`, `auth` and `agents` are not
launches, and neither is text that only mentions `claude -p`: the arguments of `git commit`, `echo`, `printf`,
`grep` and `cat`, string literals inside a `python3 - <<E` heredoc, a heredoc written to a file the command does
not run, a `$(cat <<E … E)` commit message. Such a command counts 0 and runs at 30/30. A heredoc written to a path
and run in the same command (`cat > d.sh <<E … E; bash d.sh`) is read as that script, a `$(…)` whose command starts
a launch script counts that launch, and `env $vars "$REAL" -p` counts 1.

## What the worker is told

A refusal ends with a smaller command that fits where there is one: the same script at `-j 2` (or `-j 1` when one
run is already going) for the parallel rule; the same script at `-j 1` with the first K scenes for the daily cap, K
being the launches left. Where there is none (0 left, a guarded file, past the plan) it ends with the `guard allow`
line for the user, and `agents/worker.md` tells the worker to write that line under `## Waiting on you` in its
notes and go on with everything else.

The worker sees its count while it fills:

- at session start: `usage-guard: 19/30 launches already used today for <project>, 11 left` (at 0 too);
- on every allowed launch, Bash or Agent: `usage-guard: 12/30 used today, 18 left`;
- on the launch that reaches 24, and again at 29: `usage-guard: 24/30 used, 6 left today: plan the remaining
  checks to fit`;
- a command of 3 or more launches that would take over half of what is left is refused once and counts nothing;
  the identical command sent again within 10 minutes runs.

After a launch command ends, a PostToolUse hook counts the headless sessions it really started (session files of
the project whose first record is newer than the command). If that is more than was counted, the count is raised,
the log gets a `RECOUNT` line and the worker is told.

A log line is cut at 120 characters. When the launch sits past the cut (`git commit -m "…" && bash run.sh -j 2`),
the line shows the first 50 characters, ` … `, then the part that launches, so a counted commit can be told from
a miscount. On 15 Nov eight such lines looked like edits and commits counted as launches; each ended in a real
`run.sh` call (`fixtures/nov15-commands.json` holds them in full).

For a script that builds the claude command itself, the worker can pass the flags through `CLAUDE_GUARD_FLAGS` when
the script reads that variable (`CLAUDE_GUARD_FLAGS="--max-budget-usd 0.50 --max-turns 15" bash run.sh -j 2 a01`),
or edit the script.

Subagents also count toward the 30. Every subagent a worker starts is rewritten to the `helper` type (40 turns,
low effort) and the hook sets its model on the call itself: Sonnet, or Haiku when the worker asked for Haiku. An
expensive request is logged as `model=opus requested, forced sonnet`. A model set on the call outranks the agent
file, so a `helper.md` a project supplies cannot raise it.

One type is left as it is: `report-writer`. A worker's `report-writer` subagent keeps its type and runs on Opus
(logged as `report-writer kept on opus`). It still counts 1 toward the 30, and the at-once and repeat rules apply.

`run-agent` starts every worker with `CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3
CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`. `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` is not set: under it Claude Code
ignores a model set on the call, and a `report-writer` subagent ran on Sonnet (checked on 2.1.325, 14 Nov). The
hook does the forcing instead. With depth 1 a `report-writer` subagent cannot start its own checker subagent; the
headless route (`claude -p --agent report-writer … --max-budget-usd N --max-turns N`) can.

## Your commands

```
guard status                 today's count, unlock, what is running (project of the current directory)
guard allow 2h               lift the parallel limit and the daily cap for this project (also: 45m, until 9pm)
guard revoke                 end the unlock now
guard log [n]                the last n decisions (default 20)
guard usage [today|week|YYYY-MM-DD] [project]
                             FE tokens and API dollars: main session / subagents / headless runs, by model,
                             and the five most expensive subagents
guard recount [n]            set today's count from the log's ALLOW and RECOUNT lines, or to n
```

`guard allow` and `guard recount` are yours alone: they refuse to run from inside a Claude session, and the hook
blocks a worker that types them. A past day's `guard usage` is saved on its first read
(`<project>/<date>.usage.json`); later calls answer from the save in under a second. While it is in force the budget and turn flags are still required. The longest unlock is 24 hours.

The status line shows `guard 7/30 12.4M FE` once a project has a counted launch today, and
`guard 7/30 12.4M FE unlocked→21:00` during an unlock. At zero it shows nothing.

## Files

```
~/.cache/claude-guard/log                          every decision: time (ET) | project | ALLOW/BLOCK | count | command | reason (logs before 2026-12-23 also hold ASK and OK lines)
~/.cache/claude-guard/<project>/<date>.count       launches counted today (ET date)
~/.cache/claude-guard/<project>/<date>.dispatched  subagent tasks allowed today (for the repeat check)
~/.cache/claude-guard/<project>/<date>.fe          today's FE tokens, for the status line
~/.cache/claude-guard/<project>/allow              unlock: expiry (epoch, then ET text)
~/.cache/claude-guard/<project>/live/<agent_id>    one file per running subagent (ignored after 2 hours)
~/.cache/claude-guard/<project>/runs/<tool_use_id> an allowed launch command, until its PostToolUse recount
~/.cache/claude-guard/<project>/confirm/<hash>     a big run turned back once, waiting for the resend (10 minutes)
~/.cache/claude-guard/<project>/<date>.usage.json  a past day's `guard usage` totals
~/.cache/claude-guard/sessions/<session_id>        sessions known to be worker sessions
```

The project is the name of the git root above the working directory (the directory itself outside a repo).

## Install

`install.sh` links `~/.claude/hooks/usage-guard` to this directory and `~/.local/bin/guard` to `guard`, and the
repo's `settings.json` carries the hooks:

```json
"PreToolUse": [
  {"matcher": "Bash|Monitor", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10, "onFailure": "block"}]},
  {"matcher": "Agent", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10, "onFailure": "block"}]},
  {"matcher": "Edit|Write|NotebookEdit", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10, "onFailure": "block"}]}
],
"PostToolUse":   [{"matcher": "Bash|Monitor", "hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10}]}],
"SessionStart":  [{"hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10}]}],
"SubagentStart": [{"hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10}]}],
"SubagentStop":  [{"hooks": [{"type": "command", "command": "python3 ~/.claude/hooks/usage-guard/usage_guard.py", "timeout": 10}]}]
```

Needs Claude Code 2.1.296 or later (`autoCompactWindow` in `helper.md`; hook input `agent_type`) and `python3` on
PATH. `onFailure: block` means a hook that cannot run blocks the tool: without `python3`, every Bash call of every
session is refused until the hooks are removed from `settings.json`.

To turn the guard off, delete those entries from `~/.claude/settings.json` (and the repo's `settings.json`).

## What it stopped, and what it stops now

```
python3 hooks/usage-guard/replay_bash.py --blocked            on a Mac, on Linux and in WSL alike
python3 hooks/usage-guard/replay_bash.py --blocked -v         every stop, not only this month's
python3 hooks/usage-guard/replay_bash.py --blocked --show 2026-11-01
```

It reads every BLOCK and ASK line of `~/.cache/claude-guard/log`, finds each stop's full command in the session
transcripts under `~/.claude/projects/` (the log keeps 120 characters), and gives it to today's guard with the real
home's guarded paths, the count and the running sessions of that moment, and a scratch state folder. Nothing is
launched and nothing outside a temp folder is written. It prints one row per rule: stops then, stops now, and how
many of the stops a person read as harmless, true or unclear still stop. Those readings are in
`fixtures/stops-read.tsv` (time, label, why), made on the author's Mac; a stop with no line there is `unread`, so
on another machine the first two columns are the result and the labels are yours to add. A project folder that is
gone is restored from git for the replay (scripts only); a clone that is gone is read as this one.

## Tests

```
bash hooks/usage-guard/test.sh           the cases in a temp HOME with a fake claude (Linux: bash 4, GNU date), then the Bash replay below
python3 hooks/usage-guard/replay_bash.py <log dir> [--all] [-v]
                                         real Bash commands from a project's logs through the hook; by default
                                         the assistant-agent commands since Nov 4 (51 of 51 full-suite -j 4 runs blocked)
python3 hooks/usage-guard/replay_agents.py
                                         the 63 Agent launches of Oct 25-31 (Spire) through the hook, one row each
```

None of them starts a real `claude`: the only one on PATH is a fake that exits 99 and leaves a marker, and each test
fails if the marker appears. `--now <epoch>`, `--live <n>` and `--state <folder>` on the hook's command line set the
clock, the number of running headless processes and the folder the counts are kept in for these tests; the installed
command passes none of them, and no environment variable changes what the hook decides.

## Limits

- The scanner reads shell text; it does not run it. A launch hidden well enough (a script generated and run in two
  separate commands is still caught; a base64 blob piped to a shell is not) gets through. It is a seat belt against
  a worker that is not trying to cheat, with the guard-state rule for the obvious cheats.
- A command the guard cannot read runs, so a launch behind a script that is unreadable when the command is sent is
  not counted.
- A script that can launch is treated as launching whatever subcommand is given (`e2e.sh clean` is held to the same
  flags as `e2e.sh run`).
- An unknown list size (`while read`, `$SCENES`) is assumed to be more than 2 when run in parallel.
- Two descriptions that match exactly are a repeat even when the prompts differ, so a worker that names two
  different tasks the same way must rename one.
- The first `guard usage` of a past day reads every log of the project: 30 s to a few minutes on a large one
  (199 s for slay-the-spire-advisor on 15 Nov, 0.2 s after that).
- The PostToolUse recount needs real session files, so it sees nothing for a background command (it ends before
  the launches do) or a fake `claude`.
