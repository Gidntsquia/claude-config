---
paths:
  - "hooks/**"
  - "settings.json"
  - "skills/judge-loop/**"
---

# The usage guard and settings.json.

- `settings.json` is the user's to edit. In a worker session the usage guard refuses a write to it (the repo's, `~/.claude/settings*.json` and a project's `.claude/settings*.json`), at once and with the line `guard allow edits 30 "<why>"` for the user; no session sees a Yes/No prompt from the guard. Reading it passes (python and node too), and so does a write to the `settings.json` of a home the command made for itself.
- The usage guard counts no launch for a Bash command that names `judge-loop.py`: since the entry file was split into modules (14d7ef3) it holds no `claude` call for the scanner to find (`shellscan.analyze` gives 0 for `check`, `baseline` and `round`, seen 2026-12-23 with the guard before and after the refusals change; before the split, 3 calls in one command counted 3). The judge sessions, started in `~/.cache/judge-loop/`, are not counted either, so the loop is held by its time limit, not by the 30 a day.
- The usage guard that watches a session is the installed one (the clone `~/.claude/hooks/usage-guard` points at), not a worktree's: a change to the guard is live for workers only after it is merged there. A worktree's copy is tried with `hooks/usage-guard/test.sh` (Linux) and `python3 hooks/usage-guard/replay_bash.py --blocked` (every stop in `~/.cache/claude-guard/log` against today's rules; labels in `hooks/usage-guard/fixtures/stops-read.tsv`).
