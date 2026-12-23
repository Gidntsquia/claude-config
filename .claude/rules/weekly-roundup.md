---
paths:
  - "skills/weekly-roundup/**"
---

# The roundup's pictures.

- weekly-roundup pictures (`skills/weekly-roundup/snapshots.py`): each is taken in a temporary worktree at the week's last commit: recipe, else the README's picture, else the README drawn as a page. A stored picture is never taken again; delete its file and its entry in the week's `pictures.json` to retake it. The page shows the picture alone: no caption, and nothing where a project has none (the user's words, 2026-12-23). No run changes an earlier week: `build_archive.py` writes stored weeks back as they are and `snapshots.py` writes only the folder of the week it is given. terminal-pet's recipe needs a newer cargo than 1.65; without it the README picture is used.
