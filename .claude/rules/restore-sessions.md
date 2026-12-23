---
paths:
  - "skills/restore-sessions/**"
---

# What Claude Code leaves behind at a stop.

- restore-sessions, seen with Claude Code 2.1.353 (2026-12-20): an orderly stop (SIGTERM, a WSL or Windows restart) lets Claude delete `~/.claude/sessions/<pid>.json` and write closing lines to its transcript, 1 to 12 s before the stop `journalctl` gives; only a killed Claude leaves its file. So `find_sessions.py` counts a session as open at the stop by either sign (transcript written in the last 60 s). There is no process file while the trust question ("Trust this repository?") is up. Grey suggestions are dim (SGR 2) in `capture-pane -e`. The "Resume from summary" menu could not be brought up on 2.1.353 (nor with `CLAUDE_CODE_RESUME_THRESHOLD_MINUTES` and `CLAUDE_CODE_RESUME_TOKEN_THRESHOLD`); the test draws it from a capture of 2026-12-12. `evals/e2e.sh` (`prep`, then `run`, `skill`, `ask`, each after a `clean`) drives real Claudes on the private server `rs-e2e`; a server started from a Claude session needs `env -i`, or its Claudes inherit that session's variables.
