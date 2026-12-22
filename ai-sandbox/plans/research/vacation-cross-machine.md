# Research: carrying Claude Code work to a second machine, and release practice elsewhere (2026-12-21, 10:43 PM ET, tier external)

Answers: what Claude Code keeps per machine, can sessions move between machines, remote control of a home PC, approaches for a second machine, release practices of dotfiles repos, Linux-to-macOS script breakage.

## Per machine (code.claude.com docs)
- Transcripts (`~/.claude/projects/<project>/<session-id>.jsonl`), history and auto memory (`~/.claude/projects/<project>/memory/`) stay on each machine; `<project>` comes from the working-directory path, so `/home/...` and `/Users/...` do not line up (inference). `autoMemoryDirectory` can move memory. https://code.claude.com/docs/en/claude-directory , /sessions , /memory
- Local- and user-scope MCP servers live in `~/.claude.json`; only a repo's `.mcp.json` travels. https://code.claude.com/docs/en/mcp
- `.claude/settings.local.json`, `~/.claude/plugins` and the login (Keychain on macOS) are per machine. https://code.claude.com/docs/en/authentication

## Moving sessions
- `claude --teleport` pulls a cloud session into a checkout (subscription login, clean git state, same repo, branch pushed); the copy is separate. A terminal session cannot be pushed to the cloud; `claude --cloud "<task>"` starts a new one. https://code.claude.com/docs/en/claude-code-on-the-web
- `claude --resume` reads local history only; it accepts a path to a `.jsonl`, whose format is internal. https://code.claude.com/docs/en/sessions

## Reaching the home PC
- Remote Control (`claude remote-control`, `/remote-control`) steers a session on the home PC from claude.ai/code or the phone app; needs a subscription login; the PC and the `claude` process must stay up; server mode exits after about 10 minutes awake without network. https://code.claude.com/docs/en/remote-control
- Claude Desktop on a Mac can run sessions on a remote machine over SSH. https://code.claude.com/docs/en/desktop-ssh
- WSL: `vmIdleTimeout` and `instanceIdleTimeout` shut down an idle VM or distro. https://learn.microsoft.com/en-us/windows/wsl/wsl-config

## Approaches for a second machine
1. Git plus install script: carries what is committed; not sessions, memory, user-scope MCP servers or login; works with the PC off; depends on pushing everything before leaving.
2. Dotfile managers (chezmoi, yadm): same, plus per-OS variants; costs a migration of install.sh.
3. Remote into the PC: carries everything; needs PC, WSL and network up for the whole trip.
4. Cloud sessions: carry only the project repo; user-level `~/.claude` config does not load.
Recommended: 1 as the base, Remote Control as an optional extra, cloud as fallback. No experienced-user consensus was found for a 1–3 week trip; the ranking is the researcher's judgment. Sources: https://dev.to/landb/my-claude-code-setup-lived-on-three-machines-and-none-of-them-agreed-17ok , https://yadm.io/docs/alternates , https://www.chezmoi.io/user-guide/machines/windows/ , https://code.claude.com/docs/en/cloud-environments

## Release practices elsewhere
1. Fresh install in CI on macOS and Linux: webpro/dotfiles. https://github.com/webpro/dotfiles/blob/main/.github/workflows/dotfiles-installation.yml
2. Upgrade test from the previous release: Zarf. https://github.com/zarf-dev/zarf/blob/main/.github/workflows/test-upgrade.yml
3. ShellCheck in CI: chezmoi. https://github.com/twpayne/chezmoi/blob/master/.github/workflows/main.yml
4. Hand-written changelog: https://keepachangelog.com/en/1.1.0/ ; obra/superpowers RELEASE-NOTES.md.
5. Pre-release then promote: `gh release edit --prerelease/--latest`, `gh release create --verify-tag`. https://cli.github.com/manual/gh_release_create
Recommended: 1, 3, 4 plus a pre-release installed on the real Mac and then promoted; 2 if the installer changed since the last tag.

## Linux/WSL to macOS breakage
- `/bin/bash` 3.2: no `declare -A`, `mapfile`, `${x,,}`; empty arrays fail under `set -u` (general knowledge).
- BSD tools: `sed -i ''`, `date -v`/`-j -f` for `date -d`, `stat -f` for `stat -c`, `readlink -f` only from macOS 12.3; no `timeout`.
- Case-insensitive filesystem: git warns "the following paths have collided".
- Hard-coded `/home/...`, `/mnt/c`, `powershell.exe`.
- Checks: run the installer and hooks on macos-15 with `/bin/bash`; `git ls-files | tr A-Z a-z | sort | uniq -d`; one real install on the Mac.

## Plugins
`version` in plugin.json is optional; tags are not required for a plain install. https://code.claude.com/docs/en/plugins-reference

## Unverified
- That the Mac's APFS is case-insensitive (`diskutil info /` on the Mac shows it).
- Known Claude Code problems with a symlinked `~/.claude` (https://kumestra.github.io/posts/202604/0403-claude-code-config-sync-design returned 404).
