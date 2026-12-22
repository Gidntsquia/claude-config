# Research for the 15 Nov replan (three researchers, 5:06–5:09 PM ET, 2026-11-15)

Paths: guard code `~/files/claude-config/hooks/usage-guard/` (`usage_guard.py`, `shellscan.py`, `guard_cli.py`, `test.sh`);
decision log `~/.cache/claude-guard/log`; per-project state `~/.cache/claude-guard/<project>/`.

## False counts today

Seven ALLOW lines for assistant-agent on 2026-11-15, all during the `guard allow 2h` unlock (until 6:24 PM ET):

| Time (ET) | Count after | Command (as logged, cut at ~120 chars) | Logged as |
|---|---|---|---|
| 4:26:34 PM | 35/30 | `python3 - <<'E' p='.claude/agents/assistant.md' …` | 1 launch, 1 at once |
| 4:26:56 PM | 64/30 | `git add .claude/agents/assistant.md && git commit -q -m "agent: retile is one call…` | 29 launches, 2 at once |
| 4:34:24 PM | 67/30 | `python3 - <<'E' … def rep(a,b)…` | 3 launches, 2 at once |
| 4:35:35 PM | 96/30 | `git add … && git commit -q -m "agent: a note between calls is reply text…` | 29 launches |
| 4:44:44 PM | 129/30 | `git add .claude/agents/assistant.md mcp/server.py && git commit -q -m "agent: reply capped at 30 words…` | 29 launches |
| 4:53:43 PM | 130/30 | `python3 - <<'EOF' p='tests/agent-replay/scenes/r24_phone_mode.py'…` | 1 launch |
| 4:54:16 PM | 159/30 | `git add tests/agent-replay/scenes/r24_phone_mode.py && git commit…` | 29 launches |

121 launches that never happened. The count file reads 160; without these lines the day is 39 (30 before the unlock
plus real runs of 4, 3, 1 and 1). Earlier the same day, 12:02:47 AM ET: a `cat` of a task output file was counted as
19 launches (0 → 19), which led to the first daily-cap block at 3:28 AM at 19/30. After 30/30, edits and commits were
blocked too (log lines 71–72). The full command texts are in the assistant-agent session logs
(`~/.claude/projects/-home-jaxon-files-assistant-agent/`), not in the guard log.

## Cause in shellscan.py

- 29 = the number of files not starting with `_` in `assistant-agent/tests/agent-replay/scenes`. A scan that reaches
  `tests/agent-replay/run.sh` with no scene names goes `Scan.script` (494–502) → `_listable` (516–531), which globs the
  scene list and sets `L.n = 29` (512).
- `python3 - <<'E'`: `Scan.cmd` (721–730) passes the heredoc body to `Scan.code` (533–559). `code` treats only comments
  and triple-quoted strings as data (535–537). Text in ordinary `'…'`/`"…"` strings that mentions `claude -p` or a `.sh`
  path still matches the argv regex (541–548), the system/run regex (549) and the "scripts this file starts" regex
  (555–558); the last opens the named script, so a script with `-j` yields the 2-at-once and 3-launch results.
- Commit message: not confirmed (log truncates the command). The only way quoted text is scanned is `lex`: inside a
  double-quoted word, `$(…)` (122–126) and backticks (127–132) go into `w.subs`, and `Scan.shell` scans every sub as a
  command (569–571); the path-script rule (747–750) then resolves run.sh. Backticks in a double-quoted `-m` message, or
  `-m "$(cat <<'E' … E)"`, would do this.

## Gaps 1–3

- Gap 1 (script written by heredoc and run in the same command): `_resolve` (436–461) only returns files that exist on
  disk (`os.path.isfile`, 459); `bash d.sh` resolves to None (718) and `_script` returns [] (761–762). The `cat > d.sh`
  heredoc is attached to `cat` (`split_cmds` 322–324) and nothing reads it.
- Gap 2 (suite counted as its `-j` value): in `Scan.script` (494–513) with no positional scenes, `listed` comes from
  `_listable` (502); when no `ls/for/find … *` glob is readable it is None, line 510 sets `L.conc = jn`, `L.n` stays
  None and `Launch.total` (39–40) returns conc.
- Gap 3 (`env $vars "$REAL" -p …`): the `env` branch of `Scan.cmd` (611–619) only skips words starting with `-` or
  matching `\w+=`; `$vars` becomes the command word (631), `_is_claude` is false (369–377), return [] at 751.

## Scanner approach

Recommended (B): keep the lexer and add targeted rules. `code()` treats every string literal as data; `cmd()` returns
early for data commands (git commit -m, echo, printf, grep, cat); heredocs redirected to a path are kept as a
written-files map that `_resolve`/`_head` read. No new dependency; existing test parsing unchanged.
Set aside: (A) a real bash parser (bashlex / tree-sitter-bash): exact but a rewrite and a new dependency. (C) lexer
tweaks only (no backtick subs, all quoted text inert): breaks `bash -c "claude -p hi"` and misses `$(…)` that bash runs.

| Command | Today | Under B |
|---|---|---|
| `git commit -m "run tests/agent-replay/run.sh -j 4"` | 0 | 0 |
| `python3 - <<'E' … open('x.sh','w').write('claude -p hi') … E` | 1+ | 0 |
| `cat > d.sh <<'E' … claude -p hi … E; bash d.sh` | 0 | 1 |
| `bash -c "claude -p hi"` | 1 | 1 (lines 713–714) |

## guard usage speed

`cmd_usage` → `usage_data` → `scan` (guard_cli.py:162–243). The only file filter is mtime ≥ start − 1 day (167, 175),
no upper bound for a past date. Every such .jsonl is read whole (177) and each line holding "usage" parsed. For
slay-the-spire-advisor on 2026-10-29: 152 of 162 files, about 3,896 MB. No per-day cache; the only file written is
today's `<date>.fe` (`cmd_fe_refresh`, 300–307). The evaluator's run (plans/checks/r5/r18.txt) took `real 2m53s`.

## claude-config state

On main, level with origin/main, HEAD 880d276. Modified, not committed: CHANGELOG.md, agents/worker.md,
demos/guard/demo2.sh, hooks/usage-guard/README.md, hooks/usage-guard/test.sh, hooks/usage-guard/usage_guard.py,
skills/run-agent/scripts/launch.py, run-agent.sh, runner.sh, test.sh (the report-writer patch, applied), plus
agents/evals/report-writer/ledger.jsonl and untracked bin/run-agent-dev, skills/run-agent-dev/ (another session's).
worker.md:7 reads `tools: Agent(helper, report-writer), …`; launch.py has 0 `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` matches.
Worker env today: `CLAUDE_CODE_SUBAGENT_MODEL=sonnet CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS=3 CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`.
plans/checks/r5/r15.txt: env shown, "subagent model" section empty, because the demo's Agent call ("Say ok") was
blocked as already dispatched at 3:38 AM; so the run did not show which model the subagent got.
test.sh holds about 95 assertion calls (grep count).

## Worker after a block

Assistant-agent worker sessions on 2026-11-15 with real blocks: 4d9ac8e4 (12 blocks), 5bb44c75 (14), 10bf0d38 (6),
0d37fc4c (4). Block texts seen: about 22 × "N parallel headless claude runs (max N) (N already running). Run -j N or one
scene; ask the user to run `guard allow` for a full suite." (`bash_hook`, usage_guard.py:274); about 9 × "N/30 headless
launches used today for assistant-agent; this adds N. Run at most N more today (single scenes), or ask the user to run
`guard allow`…" (usage_guard.py:278); about 5 × "guard state is edited by the user only" (`R6`, line 35, `tamper()` 208).
What the worker did next (approximate, keyword pass over the next 6 records):
- waited or scheduled, 2+: "Waiting for midnight ET so the guard's daily count allows the reruns"; `sleep 1150` loops
  (4d9ac8e4) and a background `until ! pgrep -f …` watcher (5bb44c75, 10bf0d38). No cron or `at`.
- asked for `guard allow`, 5.
- retried the same or a reworded command, 4.
- cut down to fewer launches, 11: "the guard allows me one scene at a time. Running them singly."
- other, 22: mostly false positives (python edits, commit messages, `cat` of output files that mention run.sh).
Nothing the worker saw before its first cap block told it the count: "/30" appears only inside block texts.
worker.md lines 91–99 describe the limits and say to "ask the user to run `guard allow 2h`"; nothing on counting or
remaining slots.

## Hook output fields

Hooks doc (code.claude.com/docs/en/hooks, first 100k characters read), Claude Code 2.1.325:
`hookSpecificOutput.additionalContext` reaches the model for PreToolUse (on allow, shown next to the tool result),
PostToolUse, SessionStart and UserPromptSubmit. Plain stdout on exit 0 is context only for UserPromptSubmit and
SessionStart. `systemMessage` is shown to the user, not the model. "Claude never sees stderr from a hook that exits 0."
`agent_type` is "Present when the session uses `--agent` or the hook fires inside a subagent".

## Build route

`usage_guard.py:444` tests `data.get("agent_type") == "worker"`; the only other path (line 450) needs a marker file
made after a worker hit. A plain `claude` session and its subagents are not guarded. CLI: a positional prompt starts an
interactive session with that first message; `--model`, `--effort`, `--permission-mode` work interactively.
worker.md is 151 lines (frontmatter 1–9: `model: sonnet`, `effort: medium`, `permissionMode: acceptEdits`); no line
depends on `--agent worker`. run-agent has no way to launch without `--agent` (run-agent.sh:470–473).
evaluator.md:21 reads `plans/WORKER_NOTES.md`; nothing looks up the builder by agent type.
