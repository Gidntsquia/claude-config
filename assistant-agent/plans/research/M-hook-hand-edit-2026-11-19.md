# Research 2026-11-19: the hook removal by the user's hand, and what is left for the worker

Read by the researcher on 2026-11-19, 10:36–10:37 PM ET. CC = `/home/jaxon/files/claude-config`, AA = `/home/jaxon/files/assistant-agent`.

## The hook block

- `~/.claude/settings.json` is a regular file (8803 bytes), not a link; its content differs from `CC/settings.json`.
- `PermissionDenied` block: lines 83–93 in `~/.claude/settings.json`, lines 82–92 in `CC/settings.json`. Same text in both:
  `"PermissionDenied": [ { "hooks": [ { "type": "command", "command": "~/.claude/skills/run-agent/scripts/run-agent.sh --denied", "timeout": 10 } ] } ],`
- The `--denied` hook is the key's only entry, so the whole key goes. The block ends with `],` and `"PreToolUse"` follows, so no other comma changes.
- Source: `grep -n` and `sed -n 79,93p` on both files.

## The guard

- The refusal "guard state is edited by the user only" is rule R6, `CC/hooks/usage-guard/usage_guard.py:43`, applied to Edit, Write and NotebookEdit at line 560 through `protected()` (lines 188–200).
- Protected: `~/.claude/settings.json`, `~/.claude/settings.local.json`, `CC/settings.json`, any `.claude/settings*.json`, `worker.md`, `~/.local/bin/guard`, `~/.cache/claude-guard`, everything under `~/.claude/hooks`.
- Bash is covered too: lines 323 and 328 test the TAMPER regex (line 42) and shellscan.
- `~/.claude/run-agent/denied-until` and `~/.cache/claude-config` are not protected.
- No way to allow one edit exists in the code or in `CC/hooks/usage-guard/README.md:23`; `guard allow` is refused for the worker.

## State today

- `~/.claude/run-agent/denied-until` exists (25 bytes, dated Nov 1), content `denied-until: 2026-11-08`.
- `~/.claude/run-agent/denied.log` has 51 lines, newest 2026-11-19 10:32 PM ET.
- CC HEAD is 44b2598 "uv.lock: version 1.3.0b4, in step with pyproject.toml"; working tree clean; 0 ahead, 0 behind upstream.
- `~/.cache/claude-config/removed/assistant-agent-evalchk-2026-11-18` exists: 307 files, 1.8 MB; nothing else is in `removed/`.

## CHANGELOG format

- `CC/CHANGELOG.md` opens with `## Unreleased`, plain `- ` bullets. The release heading below it is `## v1.3.0-beta.4 — 2026-11-18` with `### Highlights ✨` under it.
- `AA/plans/WORKER_NOTES.md:85` holds an entry the last worker drafted, starting `- 2026-11-18:`.

## What the last worker tried

- Settings: the Edit tool on both files, refused with `PreToolUse:Edit hook error: [command hook]: blocked by usage-guard: guard state is edited by the user only`. No other route was tried.
- Folder: `rm -rf plans/evalchk` inside a longer command, then `rm -r "<abs path>"` alone; both refused with `Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Destructive or Unwanted Actions]`. It then used `mv`.
- Source: `AA/plans/WORKER_NOTES.md:106-118`. Lines 124–125 there warn: delete `denied-until` only after the hook is gone.

## install.sh --check

- The only FAIL line today is the PermissionDenied one. With the hook gone, `install.sh:269` prints PASS "PermissionDenied hook not in settings.json".
- `--check` reads only `~/.claude/settings.json`; it does not notice a hook left in `CC/settings.json`.
- Nothing syncs the two files: `install.sh` copies CC's file over only with `--settings replace` (`settings_generate`, install.sh:150), the default only when `~/.claude` is inside the clone (install.sh:99); otherwise it merges keys.

## Deleting under ~/.cache

- No script in CC or `~/.claude/local-tools` uses `removed/`; neither settings file has a `Bash(rm…)` allow rule; nothing documents a purge.
- Routes found: the worker retries `rm`, an `autoMode.allow` line (a settings edit only the user can make), or the user deletes it. Recommended by the researcher: the user runs the `rm` once.

## The hand edit

- `sed -i '83,93d' ~/.claude/settings.json` and `sed -i '82,92d' /home/jaxon/files/claude-config/settings.json`; check with `python3 -m json.tool FILE >/dev/null`.
- A line-range delete keeps the files' formatting; a jq or python rewrite would reformat the whole file and spoil the git diff.
