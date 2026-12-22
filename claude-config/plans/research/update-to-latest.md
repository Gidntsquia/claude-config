# Research: update this PC's install to the latest release

Researcher run 2026-12-05, 17:28 ET, tier repo, read-only.

## Release and clone state

- Latest full release: v1.3.1, published 2026-11-29 13:33 ET (`gh release view --repo Gidntsquia/claude-config --json tagName,publishedAt,isPrerelease`). It points at d3bf827, the local HEAD.
- After `git fetch --tags origin`: main and origin/main are equal (0 behind, 0 ahead); `git describe --tags --exact-match` prints v1.3.1.
- The fetch refused to update the local v1.1.0 tag ("would clobber existing tag"): local and remote v1.1.0 differ. v1.3.1 is not affected.

## Where the version number comes from

- `install.sh` line 32 reads `version` from `pyproject.toml`; line 708 writes it into `~/.claude/claude-config.json`. A plain `./install.sh` rerun rewrites the key.
- `pyproject.toml` line 3 reads 1.3.0 at the v1.3.1 commit, so every v1.3.1 install records "version": "1.3.0".

## Install state on this PC

- `./install.sh --check` ends `all checks passed`; no FAIL line; one WARN: `WARN leftover from an older install, safe to delete: /home/jaxon/.claude/local-tools/__pycache__.pre-link`.
- `~/.claude/settings.json` is a separate file, not a symlink. It and the clone's `settings.json` have 0 lines matching `descent-of-essence`, `Wordbound` or `**Trusted repo**`, so UPDATING.md's 1.3.0-to-1.3.1 settings step has nothing to delete.
- Claude Code 2.1.337 (needs 2.1.296 or newer); uv 0.12.10 at `/home/jaxon/.local/bin/uv`.
- run-agent MCP server is registered and connected (`claude mcp list`), server `/home/jaxon/.claude/skills/run-agent/mcp/server.py`.
- 0 dangling symlinks under `~/.claude` (maxdepth 3); 0 links pointing at the removed `wsl/local-tools/` path.

## What UPDATING.md still has to change

Nothing: clone, links and settings are at v1.3.1. The only stale item is the recorded version number, which follows `pyproject.toml`.
