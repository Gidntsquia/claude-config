---
paths:
  - "hooks/**"
  - "settings.json"
  - "skills/judge-loop/**"
---

# The usage guard and settings.json.

- `settings.json` is the user's to edit. In a worker session the usage guard refuses a write to it (the repo's, `~/.claude/settings*.json` and a project's `.claude/settings*.json`), at once and with the line `guard allow edits 30 "<why>"` for the user; no session sees a Yes/No prompt from the guard. Reading it passes (python and node too), and so does a write to the `settings.json` of a home the command made for itself.
- The usage guard counts no launch for a Bash command that names `judge-loop.py`: since the entry file was split into modules (14d7ef3) it holds no `claude` call for the scanner to find (`shellscan.analyze` gives 0 for `check`, `baseline` and `round`, seen 2026-12-23 with the guard before and after the refusals change; before the split, 3 calls in one command counted 3). The judge sessions, started in `~/.cache/judge-loop/`, are not counted either, so the loop is held by its time limit, not by the 30 a day.
- The guard reads the real usage from `~/.cache/claude-guard/usage-reading`, which `statusline.sh` writes on every update that brings the limits (2026-12-23). The file is in the guard's own folder, where a worker's write is refused, and not in the status line's `$TMPDIR` cache. Under 10 minutes old it replaces the 30-a-day rule, and with it the big-run rule and the plan-against-what-is-left check, which are built on the 30; the launch plan itself is still asked for. Replay of the 122 logged stops with a 25% reading: 0 of 91 harmless and 15 of 20 true stops remain (2026-12-23, 10:20 PM ET).
- A status line draws only in an interactive session, so a headless worker (`claude -p`) alone on the machine has no fresh reading and stays on the 30 a day.
- The usage guard that watches a session is the installed one (the clone `~/.claude/hooks/usage-guard` points at), not a worktree's: a change to the guard is live for workers only after it is merged there. A worktree's copy is tried with `hooks/usage-guard/test.sh` (Linux) and `python3 hooks/usage-guard/replay_bash.py --blocked` (every stop in `~/.cache/claude-guard/log` against today's rules; labels in `hooks/usage-guard/fixtures/stops-read.tsv`).
- A call of the installed `run-agent.sh` counts as no launch, whatever its options and wherever it stands in a command (`shellscan.is_run_agent`: the file `~/.claude/skills/run-agent/scripts/run-agent.sh` resolves to, or this clone's; a file of that name elsewhere is scanned like any script). Before, the scanner found the `claude --agent` start in its text and counted 1, so the 95% stop refused 10 hand-offs (2026-12-24 to 12-28). `EXEMPT` still matches a whole command only (2026-12-28).
