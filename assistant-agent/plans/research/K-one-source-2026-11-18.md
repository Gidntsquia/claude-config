# K: the assistant's files in two repos (read 2026-11-18, 8:42–8:46 PM ET)

Paths: AA = `/home/jaxon/files/assistant-agent`, CC = `/home/jaxon/files/claude-config`.

## What exists twice

| AA | CC | Difference |
|---|---|---|
| `.claude/agents/assistant.md` (regular file) | `agents/assistant.md` | frontmatter lines 14 and 20 only; body the same |
| `mcp/server.py` | `assistant/mcp/server.py` | none |
| `scripts/hooks/guard.py` | `assistant/hooks/guard.py` | line 31 only: `SERVER = os.path.join(HERE, "..", "..", "mcp", "server.py")` in AA, `HERE, "..", "mcp"` in CC |

CC's copies are newer (commit 238bb09, 2026-11-18 11:51 AM ET; AA's are from 2026-11-17 2:04 and 2:09 PM ET) and CC's
`agents/` is clean. CC tracks only those two files under `assistant/`. Only in AA: `tests/` (61 files),
`scripts/tokens.sh`, `scripts/tokens.py`, `scripts/word_audit.py`, `README.md`, `AGENTS.md`,
`.claude/settings.example.json`, `.gitignore`.

## Frontmatter lines today

CC line 14: `f="$HOME/.claude/agents/assistant.md"; [ -e "$f" ] || f="$PWD/agents/assistant.md"; exec uv run --script
--quiet "$(dirname "$(readlink -f "$f")")/../assistant/mcp/server.py"`. Line 20 is the same with
`/../assistant/hooks/guard.py`. AA's lines use `$PWD/.claude/agents/assistant.md`, `/../../mcp/server.py` and
`/../../scripts/hooks/guard.py`. `readlink -f` follows a link to its target; `dirname "$f"` and `realpath -s "$f"`
(uutils coreutils 0.10.0 here) give the link's own folder.

## Global link and install.sh

`~/.claude/agents` is a link to the whole folder `CC/agents`, so every `agents/*.md` there starts from any folder;
`~/.claude/agents/assistant.md` is CC's file, not AA's (AA's `AGENTS.md` line 10 is out of date). `install.sh` line 154
(`agents_whole`) links the whole folder when `~/.claude/agents` is absent or already links into the clone, else one link
per agent; there is no skip list. `install.sh --check` lines 193–200 run only `if [ -f "$R/agents/assistant.md" ]` and
fail unless that file resolves to `../assistant/mcp/server.py` and `../assistant/hooks/guard.py`. Nothing else in CC
needs `agents/assistant.md` at that path. No CC code names AA as a repo path (`server.py:44,1397` use
`~/.cache/assistant-agent/` as a cache folder only).

## The guard's own-files rule

Both copies: line 58 `REPO = os.path.realpath(os.path.join(HERE, "..", ".."))`; line 73 `PATH_PART` matches `mcp/`,
`scripts/hooks/` and `.claude/agents/`; lines 120–125 deny a Bash command whose path resolves to `REPO/<part>` or to
`REPO/.claude/agents/assistant.md`. In CC, `REPO` is CC and none of those folders exist there, so the rule denies
nothing in the live agent today.

## Files in AA that name the agent file path

- `tests/agent-style-check.sh:8` reads `$ROOT/.claude/agents/assistant.md`; works through a link.
- `tests/guard-check.sh:27` expects a deny for a `grep` naming `.claude/agents/assistant.md` from `$ROOT`.
- `README.md:13,43,201,204` and `AGENTS.md:3,10,12`: text; lines 201–204 of the README give the old `ln -s` and say
  the paths follow `readlink -f`.
- `tests/try-server.sh`, `tests/fake-env.sh`, `tests/agent-replay/drive.py`, `scripts/tokens.sh`: compute their root
  from their own location and do not name the agent file.

## Not shown on disk

No project under `/home/jaxon/files/*/.claude/agents/` holds a symlinked agent file
(`find /home/jaxon/files/*/.claude/agents -maxdepth 1 -type l` printed nothing), so nothing here shows Claude Code
loading a project agent through a file link. The user-level folder link (`~/.claude/agents`) does load.
