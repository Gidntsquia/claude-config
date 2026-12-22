# Good changes the usage guard blocked, and paths to OK them
Answers: which usage-guard blocks stopped wanted changes, by which rule, cases where the user asked and was still blocked, what paths exist to OK a blocked action, which files the guard-state rule protects.

Researched 2026-12-20, 3:56 PM ET, tier `repo`. Source: `~/.cache/claude-guard/log`, transcripts in `~/.claude/projects/` (last 31 days).

## Blocks 2026-11-20 to 2026-12-20
48 BLOCK lines (111 since 2026-11-09). 34 from the guard-state rule R6 (claude-config 28, rag-investigation 2, deadlock-street-brawl-mod 2, terminal-pet 1, ai-sandbox 1). Other 14: 9 missing `--max-budget-usd`/`--max-turns` (claude-config 7, run-agent-skill-improver 2), 3 daily cap (terminal-pet 2, claude-config 1), 1 parallel (claude-config), 1 big run "takes 3 of your 5 left" (deadlock-street-brawl-mod).

## R6: path rule vs text rule
Only 5 of 34 R6 blocks were edits of a protected path: Write `hooks/usage-guard/hook_driver.py` (12-05 11:36 PM), Write `ai-sandbox/.claude/settings.local.json` (12-15 11:18 PM), two Edits of `hooks/usage-guard/test.sh` (12-16 7:38, 7:39 PM), Edit `~/.claude/settings.json` (12-19 3:08 PM). 29 came from the text rule (TAMPER, usage_guard.py:42, :322, :327): about 16 reads (grep/sed/cat/ls of guard files or the log, `git show` of statusline.sh, `cat plans/cleanup/*/planted.txt`), about 5 appends to `plans/WORKER_NOTES.md` quoting the block text, about 8 edits or scratch scripts outside the guard folder whose text held guard words.

## The user asked, the guard blocked
1. ai-sandbox 18f6afc3, 12-15 11:18 PM: "Also temporarily increase your context limit to 300k since you keep hitting the autocompact limit here" → Write `.claude/settings.local.json` blocked; worker gave steps by hand.
2. claude-config 2a09276c, 12-19 3:08 PM: "Increase my auto compact a bit--we're compacting too much" → Edit `~/.claude/settings.json` blocked; the user's typed `! sed -i ...` arrived as chat and did not run; a read-only grep was blocked too; 3 round trips, value unchanged.
3. claude-config 7a1ac4e5, 12-19 11:48 PM: "Continue implementing the plan. I've temporarily lifted the usage guard" (`guard allow 2h` at 11:46:52 PM) → `cat plans/cleanup/{7..10}/planted.txt` blocked by R6, which guard allow does not lift.
4. claude-config b1f261bc, 12-16 10:23 PM: "Give me a script I can run that will instantly apply the changes" → grep blocked; worker wrote `apply-guard-test-fix.sh`, user ran it (commit 18a5c55).
5. claude-config 0dd67835, 12-16 7:38 PM: Edit `hooks/usage-guard/test.sh` blocked twice; worker swapped edits in at run time via `test/fixtures/usage-guard/suite.sh`, later undone.
6. claude-config e9ccf472, 12-13 11:57 PM: "Fix the issues the tests brought up..." → two greps of usage_guard.py and a WORKER_NOTES edit blocked.
7. claude-config f24b6c6d, 12-05 11:36 PM: Write `hooks/usage-guard/hook_driver.py` blocked; driver moved to `test/fixtures/usage-guard/`.
8. claude-config ccee8b93, 12-17 10:19 PM: python edit of statusline.sh blocked for holding guard text; redone with Edit.
The user's OKs are mostly plain requests; only case 3 is a formal grant.

## Paths that exist today
None for a single R6 action. `block()` (:135-138) logs, writes stderr and exits 2. The hook never returns `ask`; its only JSON decision is `allow` on an Agent call (:550). `guard allow` (guard_cli.py:75-91, max 24 h) is read only at :333 (parallel :338, daily :347, big run :360) and :495 (Agent caps and repeat check :497-511); never by R6 (:321-328, `file_hook` :553-560) or the flags check (:356, :359). It refuses inside Claude (`inside_claude()` guard_cli.py:21-32, including a `claude` ancestor, so a `!` command probably counts; inferred). No rule reads the user's messages. One unlock on 12-13 11:16 PM was logged under project `jaxon` (run from home), lifting nothing.

## What R6 protects
`protected()` (:190-202): anything under `~/.cache/claude-guard`, the guard folder, `~/.claude/hooks`; files `~/.claude/settings.json`, `~/.claude/settings.local.json`, `<REPO>/settings.json`, `~/.claude/agents/worker.md`, `<REPO>/agents/worker.md`, `~/.local/bin/guard`; any `.claude/settings.json` or `settings.local.json` in any project. `holds_protected()` (:205-208) also blocks `rm -rf` of folders holding them. Worker sessions only (:603-610).

## Options to OK one blocked action
(a) Hook prints `permissionDecision: "ask"` and exits 0: Claude Code's prompt, answered only by the user. In auto mode `ask` goes to the prompt, except calls Claude Code's own checks flag (`.claude/settings*.json` self-modification) which the classifier may deny first. Foreground subagents pass prompts to the user; background ones show them in the main session. In `-p` the call is denied. An unattended worker waits at the prompt.
(b) A typed one-time token: visible in transcript, replayable. Weak.
(c) `guard allow --state 30m` from the user's terminal: tamper-proof but opens every guarded file for the window and needs a second terminal.
Researcher's pick: (a) for path-rule edits, with the text rule limited to commands that write; keep exit 2 in headless runs and for the cap rules. The text rule on read-only commands causes 29 of the 34 R6 blocks.
