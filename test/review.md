# Which tests are kept

| Feature | Tests before | Tests after | Faults caught |
|---|---|---|---|
| install | 107 | 95 | 3 of 3 |
| user-settings | 1 | 1 | 3 of 3 |
| updates | 1 | 1 | 3 of 3 |
| install-check | 1 | 1 | 3 of 3 |
| installed-text | 4 | 4 | 3 of 3 |
| run-agent | 179 | 140 | 3 of 3 |
| usage-api | 4 | 4 | 3 of 3 |
| evaluator-tools | 73 | 63 | 3 of 3 |
| windows-install | 8 | 8 | 3 of 3 |
| usage-guard | 9 | 9 | 3 of 3 |
| report-writer | 34 | 29 | 3 of 3 |
| restore-sessions | 32 | 32 | 3 of 3 |
| test-speedup | 18 | 16 | 3 of 3 |
| weekly-roundup | 0 | 0 | 3 of 3 |
| defer-artifact | 5 | 5 | 3 of 3 |
| update-by-claude | 3 | 3 | 3 of 3 |
| statusline | 10 | 9 | 3 of 3 |
| agent-prompts | 13 | 12 | 3 of 3 |
| terminal-setup | 9 | 9 | 3 of 3 |
| phone-pictures | 15 | 11 | 3 of 3 |
| wsl-tools | 33 | 31 | 3 of 3 |
| helper | 13 | 13 | 3 of 3 |
| assistant | 15 | 13 | 3 of 3 |
| doc-skills | 11 | 11 | 3 of 3 |
| context-trims | 6 | 6 | 3 of 3 |
| test-runner | 62 | 57 | 3 of 3 |
| **Total** | 666 | 583 | 78 of 78 |

`before` is commit 378a9fe (2026-11-28), `after` the tree now; `@test` lines only, each under its first feature tag. weekly-roundup is tested by 21 pytest functions, which are in no column. Faults are the planted ones of `bin/release/faults`.

- Merged: tests with one setup whose bodies differed only in input and expected answer are one test looping over a case list; a failing case is named in brackets on the `FAILED` line.
- Never merged: tests of different behaviours. Deleted: only where another named test checks the same behaviour.
- A cut that lowers the faults count gets a new case until the count is back.

## Beside similar projects

| Project | `@test` | Shell code lines | Tests per 1,000 lines | Commit |
|---|---|---|---|---|
| bats-core | 521 | 4,884 | 107 | e3175e2 |
| asdf v0.14.1 (bash) | 372 | 3,334 | 112 | f00f759 |
| basher | 138 | 1,242 | 111 | 7c3d238 |
| rbenv | 179 | 1,727 | 104 | 07e9b1e |
| pyenv | 606 | 9,179 | 66 | f357aa2 |
| dokku | 1,255 | 23,468 (Go not counted) | 53 | f0bc636 |
| git-extras | 106 (bats only) | 6,475 | 16 | 5e53d50 |
| this repo | 583 | 22,780 | 26 | now |

This repo's 22,780 counts every line outside `test/`, `wiki/`, `plans/` and vendored folders at 378a9fe, whatever the file type; the other rows count shell files only, so this repo's rate reads low.
