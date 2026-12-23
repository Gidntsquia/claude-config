---
paths:
  - "install.sh"
  - "install/**"
  - "INSTALL.md"
  - "UPDATING.md"
  - "planner-mcp/**"
---

# What the installer links and how it writes paths.

- `~/.claude` files are symlinks into this clone, made by `./install.sh`. `./install.sh --check` prints a PASS or FAIL line per link.
- No file that installs into `~/.claude` names the author's own repos or projects; the smoke test `installed-text` checks it.
- Windows Git Bash paths: `install.sh` writes `projects` and `repo` through `cygpath -m` (`C:/...`), and `planner-mcp/catalog.py`, `assistant/mcp/settings.py` and `agents/report-writer/cards.mjs` pass a value that starts with `/` and is no folder through `cygpath -m` (`native()`). A test that hands a path to native Python on Windows writes it to a file: MSYS rewrites path-like arguments and variables.
