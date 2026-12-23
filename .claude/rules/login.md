---
paths:
  - "scripts/**"
  - "skills/weekly-roundup/**"
  - "test/agents.bats"
---

# The login check and where a login is kept.

- Login: `scripts/login-check.sh` takes `claude`, `ps`, `curl` and `security` from PATH, so its test (in `smoke usage-api`) uses stand-ins. macOS keeps the login in the Keychain item `Claude Code-credentials`; a `~/.claude/.credentials.json` beside it can be months old. Never copy a login into a container: the roundup's container test pipes in the token of the Keychain item `claude-config-rehearsal` (WSL: `~/.config/claude-config/oauth-token`), and a session with it published an artifact (2026-12-23, Claude Code 2.1.296).
