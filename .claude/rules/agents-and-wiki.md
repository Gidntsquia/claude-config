---
paths:
  - "agents/**"
  - "helper-mcp/**"
  - "wiki/**"
---

# The wiki quotes agent files.

- `wiki/` is its own git repo (the GitHub wiki). After changing a line of `agents/*.md` that the wiki quotes, run `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes`, and commit inside `wiki/`.
