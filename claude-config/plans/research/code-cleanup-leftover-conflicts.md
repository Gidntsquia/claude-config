# Points where the audits and the repo disagreed, settled: guard text, merging parts, names outside projects use, Playwright, project names in installed files, dead files
Answers: which scripts the usage guard reads and where guard text may stand in a split file; who merges a finished part; which names of assistant/mcp/server.py must stay; how phone-shot.mjs can find Playwright without project paths; which installed files name the author's projects; which doc lines name the dead files; whether the six cards/focus PNGs can go.

Found 2026-12-19, 1:03-1:06 PM ET, at commit 2582952, by a researcher, by reading plus a simulation of the guard's scanner on scratch copies. Paths are under the repo unless they start with `/` or `~`. AA = /home/jaxon/files/assistant-agent.

## Guard text in a split script

The guard reads the first 200 lines of **every** script a worker's command reaches, comments included (hooks/usage-guard/shellscan.py:13-15, :501-558, :577-603, :778-821; usage_guard.py:42, :322-328).

- Followed when the line stands in those 200 lines: `. file` and `source file` (also `"$R/install/x.sh"`, `$(dirname "$0")`, or inside a function), `bash file`, a script started by path, `python3 file`, and a .sh or .py path inside a Python or JS process call.
- Not followed: Python imports, files sourced through a loop variable, files given to `bats`, a fourth file in a chain, anything after the 12th file of one command. Files inside hooks/usage-guard/ are exempt.
- So a short install.sh with literal `source` lines would be refused, `--check` included, when a part it sources holds guard text in its first 200 lines (tried on scratch copies). Today `./install.sh --check`, `test/run` and `bats <file>` pass.
- **Rule**: outside hooks/usage-guard/, guard text (`.cache/claude-guard`, `claude-guard/`, `guard allow|revoke|recount`, `usage_guard.py`, `usage-guard/guard`) stands only below line 200 of its file or in a .bats file run with `bats`. The loop form passes today only because the scanner cannot read it: do not rest on it.

## Who merges a finished part

- By the agent files the evaluator lands work on the user's word (agents/evaluator.md:19, :182-194: commit, fast-forward merge, push, run the install command, watch CI). agents/worker.md has no line on merging, tagging or install.sh; :121 "Commit as you go with `git add <paths>`".
- A worker merges before the verdict when the plan says so in the user's words: the plans of Dec 16-18 had `(user, "Worker merges when green")`, and their workers merged PRs #6 to #20.
- The last five `install` CI runs took 1.9, 1.9, 1.6, 2.0 (failed) and 1.9 minutes.

## Names of assistant/mcp/server.py that outside files use

- AA/tests/try-server.sh:25 loads the server by path, through the link AA/mcp/server.py, and the cases 01 to 07 use `list_panes`, `tm`, `assistant_layout`, `assistant_panes`, `assistant_launch`, `_one`, `_CS_CACHE`. assistant/hooks/guard.py:31-36 also loads it by path.
- `_test_fail` stays: AA/tests/cases/02_move_result.py:17, :32 sets `ASSISTANT_TEST_FAIL_MOVE`, read at server.py:3015 and :3412.
- `_test_hook` (one use, `ASSISTANT_TEST_BEFORE_TYPE`, server.py:2311), `--classify` (:3785) and `--usage` (:3791) have no caller in any project searched.
- After a split these names stay on the module, and server.py adds its real folder (realpath, because AA loads it through a link) to `sys.path` before importing siblings.

## Finding Playwright without project paths

- phone-shot.mjs:13-15 takes the first folder that exists among $PLAYWRIGHT_DIR, ./node_modules/playwright and two of the user's projects; the second of those has no Playwright any more.
- agents/report-writer/cards.mjs:18-55 takes $PLAYWRIGHT_DIR, ./node_modules, every `<projects>/*/node_modules/playwright`, then `npm root -g`, and prefers the first whose headless Chromium build is in ~/.cache/ms-playwright. Reuse that rule.
- Trap: "the first folder that exists" under the projects root would pick a project whose browser build (1217) is not downloaded, and pictures would fall back to Firefox (phone-shot.sh:74). Found with their browser downloaded: workout-visualizer and wordbound-crescendo (1243), the global copy (1248). No launch was tried.

## Project and people names in installed files

- gather_data.py `KNOWN_PEOPLE` (:110, 2 first names; read at :140, repeated at :25, :135, SKILL.md:64, tests/run.sh:55) and `MOVED_FROM` (:164-189, 11 projects with their old folders; read at :401-402, :411, :418, :428; described at SKILL.md:396-407). No test and no other project uses either table.
- Code files holding a project folder's name: local-tools/common/phone-shot.mjs:14; check.py:1259; make-fixture.sh:5; agents/evals/report-writer/run.sh:2, :9; skills/restore-sessions/scripts/apply.sh:4, :25, :101, :102, plan.sh:209, :210, verify.sh:6, :92, evals/e2e.sh:88-91; skills/weekly-roundup/daychart.py:8, gather_data.py:22, :235. (`terminal-pet` is also a program's name.)
- Text and data files holding them: agents/USAGE.txt:84; agents/evals/report-writer/ REVIEW.md:130, RUBRIC.md:53, ledger.jsonl; agents/report-writer/cases/; skills/restore-sessions/SKILL.md:79, :84, :95 and six recorded sessions; skills/weekly-roundup/SKILL.md:263, :402-407, project_colors.json; skills/write-readme/references/style.md:3, :108; several files of hooks/usage-guard/ (the user's).
- No test fails on them: `installed-text` (test/agents.bats:57-62) looks for three fixed strings and home paths.

## Lines that name the files to delete

wiki/How-The-Evaluator-Opens-Items.md:13 (flash-test.sh) and :96 (open-streak.sh); ARCHITECTURE.md:26 (session-waits, speed-screens) and :32 (bin/archive/). me-two-test.sh is named nowhere. The three .sh tools are linked into ~/.claude/local-tools; whether install.sh clears a dead link was not checked.

## The six pictures in agents/report-writer/cases/focus/cards

They can go; `cards/measure.json` beside them stays. check.py reads only measure.json (:2050, :2568; check_cards :566-578 takes names and sizes from it). All six are the same bytes as golden/r5/B/cards. By reading; check.py was not run without them.
