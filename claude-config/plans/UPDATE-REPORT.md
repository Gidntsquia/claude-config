# Update report: this PC's claude-config, 2026-12-05

- The install is current: release tag v1.3.1 (latest full release); `git describe --tags` prints `v1.3.1-1-gfa4d6b2`.
- Recorded version in `~/.claude/claude-config.json`: old 1.3.0, new 1.3.1 (written by `./install.sh`; no other key changed).
- Commit: fa4d6b2 on main, "Record version 1.3.1: pyproject.toml still read 1.3.0" (`pyproject.toml`, `uv.lock`, `CHANGELOG.md`). Not pushed, no tag, no release.
- Deleted leftover: `/home/jaxon/.claude/local-tools/__pycache__.pre-link` (two `.pyc` files from Oct 2026).
- Also deleted: `/home/jaxon/files/claude-config/wsl/local-tools/` (git-ignored, only `__pycache__/*.pyc`; an older layout's leftover that failed the test "the old top-level wsl/local-tools folder is gone").
- kept: none (the reinstall printed no `kept yours:` line).
- Last line of `./install.sh --check`: `all checks passed` (0 WARN lines).
- `test/run`: `PASS 557 tests`. run-agent MCP server: connected.
- Restart running Claude sessions to pick up the change.
