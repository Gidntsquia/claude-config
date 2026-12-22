# Spec: Clean this repo's code by sourced best practices, take out what AI agents leave behind, and make the cleanup a skill only the user can start

## Ask

First message: "fold the two missing things from the previous plan into this one--I simply want the evaluator to remind me to do them after we complete the main purpose of this plan. I want to do the following:
-  clean up the code in this repository in accordance with best practices from trustworthy sources
- remove AI slop/inefficiencies from the code. Research things that AI agents tend to do in code that is wrong, see where we do it, and implement a fix. I want our code to be beautiful"

Second message: "I also want to turn this sweeping code cleanup into a repeatable skill that only the user can access"

Answers:

- How it is decided that the code is beautiful: "Fresh reader, then my read (Recommended)"
- What would make you distrust the result: "It takes far too long"
- How far the structure may change: "Option 1 and 4; sweeping" (1 is "Split the giant files", 4 is "Rethink the folders too")
- What typing the skill's name in another project does: "I run it in the planner agent, and it makes a plan like this one without needing so many questions and without needing re-researching so much"

Open, each with the planner's default, which is what gets built:

1. The skill's name: `code-cleanup`.
2. The three window tests run by hand (`flash-test.sh`, `open-streak.sh`, `me-two-test.sh`): deleted; git keeps them.
3. Your project names in this public repo: code files lose them, installed text and recorded data keep them, and the tour lists where.

## What to build

"fold the two missing things from the previous plan into this one--I simply want the evaluator to remind me to do them after we complete the main purpose of this plan. I want to do the following: - clean up the code in this repository in accordance with best practices from trustworthy sources - remove AI slop/inefficiencies from the code. Research things that AI agents tend to do in code that is wrong, see where we do it, and implement a fix. I want our code to be beautiful", and "I also want to turn this sweeping code cleanup into a repeatable skill that only the user can access": make this repo's code beautiful with everything in it working as before, and keep the way it was done as a skill the user types in the planner.

## Done when

1. A new session that did none of the work reads the finished code against the fault list and names every fault planted for it; each real finding is fixed or stands with its reason in `plans/code-read.md` (R3, R4, R9, R11, R12).
2. The user opens `plans/code-tour.md` and sees on one page the folders then and now, code before and after from the worst files, what was deleted, which bugs were fixed and what the reader found (R1, R2, R13).
3. Everything the user and the agents use answers as before: recorded outputs and the old tests are equal apart from named bug fixes, `test/run` ends `PASS`, `./install.sh --check` ends `all checks passed` (R6–R8, R10).
4. `main` shows the parts landing one at a time, dead files first and then the worst code, each installed when it landed, so stopping after any of them leaves finished code (R1, R5).
5. The user types `/code-cleanup` in `claude --agent planner` in another project, answers at most one round of questions and gets a `plans/PLAN.md` made from that project's own faults, with no research on practices (R14–R18).

## Facts

Research ran before round 1 (the ask names things to look up) and again after it (the answers opened the folder and skill questions); tier `repo` plus open questions. All of 2026-12-19, 12:29–1:28 PM ET.

- What AI agents do wrong, ranked by evidence, and the tool that finds each: `plans/research/ai-code-faults.md`, "The 15 faults, ranked by evidence", "Which tool finds which fault".
- Best practices with sources, and the tool settings measured on this code: `plans/research/python-shell-practices-and-tools.md`, "The rules that fit, with sources", "Formatter and linter set-up".
- Where this repo does it: six audits, `plans/research/code-audit-*.md`, by fault letter (`code-audit-checklist.md`), with about 48 bugs, 11 of them reproduced.
- What the user has said about clean code before (few comments, reasons only; split by seam, no number; sensible file names): `plans/research/code-cleanup-earlier-runs.md`, "The user's own words, oldest first".
- An edit in this clone is live in every open session at once, because `~/.claude` links into it: `plans/research/code-cleanup-safety-net.md`, "An edit goes live at once".
- Today's tests see little of the big programs, so recorded outputs and the 774 old tests of commit 4e8cb43 are the proof: `plans/research/code-cleanup-old-suite.md`.
- Other projects, systemd units and links use some names and paths: `plans/research/code-cleanup-outside-callers.md`, "Names that must stay reachable when a file is split", "Paths that may not move".
- The usage guard refuses a worker edits of three places and any script with guard text in its first 200 lines: `plans/research/code-cleanup-locks-and-reminder.md`, "What refuses an edit"; `code-cleanup-leftover-conflicts.md`, "Guard text in a split script".
- A hidden skill typed in the planner works (live probe, 1:01 PM ET); this session took 18 min 53 s and 14 researchers before its first question: `plans/research/code-cleanup-skill-in-planner.md`, "The probe", "What this session took, for the skill to beat".
- For the evaluator only, not work for the worker: two items are left for the user to run. The worker does not run them, and they decide no check. After the verdict is carried out (after the "Shipped" card when shipping), the evaluator draws one more card titled "Left for you to do" from `plans/research/code-cleanup-left-for-you.md`, which holds both items word for word with their commands, shows it, and runs none of them.

## Requirements

Parts from: "clean up the code in this repository in accordance with best practices from trustworthy sources", "remove AI slop/inefficiencies from the code" and "turn this sweeping code cleanup into a repeatable skill that only the user can access". The reminder is the evaluator's (last bullet of Facts).

`plans/research/code-cleanup-work-list.md` ("the work list") belongs to this plan: it holds the parts in order, their notes, the proof for each and the exceptions to the audits. Where it and an audit differ, the work list holds.

A. Best practices: serves done-checks 1 to 4

1. (user, "Split the giant files") The ten parts are cleaned in the work list's order: dead files first, then the worst code first. Each big file becomes a short entry file at its old path plus the modules of its audit's split table, named by their job.
2. (user, "Rethink the folders too") Maintainer scripts move to `scripts/`, tmux and starship files to `terminal/`, the installer's parts stand in `install/`, and dead files are deleted, as the work list names them; `ARCHITECTURE.md` shows the new tree.
3. (default) Code follows "The rules that fit, with sources": one statement a line, one job a function, script logic in `main()`, specific exceptions, quoted and `local` shell variables. Files are split by seam, with no line cap.
4. (default, from his earlier words) A comment stays only when it gives a reason the code cannot show; history, measurements and restated code go. Tool docstrings and `Field` texts that a model reads keep their words.
5. (user, "It takes far too long") Each part is one pull request (part 6 is two), merged and installed by the worker when green, before the next opens (assumed: no waiting for the verdict). If a merge or install is refused, `plans/WORKER_NOTES.md` names the command left to run and the next part branches from this one.
6. (default) Each part's outputs stand in `plans/cleanup/<part>/before/` and `after/`, and `explained.txt` names the bug commit or moved path for every differing line. The old suite's files for the part run over both commits.
7. (default) `ruff`, `shellcheck` and `shfmt` with the sourced settings run in `test/run` and CI as the work list's part 1 says. No test is added for them.
8. (default) Commands, paths, flags, exit codes, output lines, file formats and environment names under "What must not change" in each audit, and the names and paths in `code-cleanup-outside-callers.md`, stay as they are.

B. What AI agents leave behind: serves done-checks 1 to 3

9. (user, "see where we do it, and implement a fix") Every fault the six audits list is fixed as they write, except those under "Where the audits are not followed" in the work list.
10. (default) Each bug is a commit of its own whose message names the input that shows it. "Next" in `ARCHITECTURE.md` loses the four lines this fixes and keeps the test-speedup line.
11. (default) No failure is hidden. A broad catch stays only where one failing item must not stop the others, and it writes the error where the caller or a log shows it.
12. (user, "Fresh reader, then my read") A new session reads each part from part 2 on, with planted faults, as the work list's "The fresh reader" says. `plans/code-read.md` holds per part the plants with the reader's line, and each finding with `fixed in <commit>` or `stands: <reason>`.
13. (user, "Fresh reader, then my read") `plans/code-tour.md`, at most about 120 lines: folders then and now, before-and-after samples from parts 2 to 5, what was deleted, bugs fixed, the reader's findings, lines before and after, where project names remain.

C. The skill: serves done-check 5

14. (user, "only the user can access") `skills/code-cleanup/SKILL.md`, 150–200 lines, has `disable-model-invocation: true` and an `argument-hint` for one folder (empty: the whole repo). Rules come first, opening "This is the user's standing instruction for this session". Typed outside the planner, it names `claude --agent planner` and stops. (assumed: the user types its name; Claude never starts it)
15. (user, "it makes a plan like this one without needing so many questions") In the planner it runs its survey script, sends one round of `researcher` agents with the fault checklist, asks one round of at most 4 questions with defaults, writes `plans/research/cleanup-ledger.md`, then `plans/PLAN.md` under the planner's headings. The question comes sooner than this session's 18 min 53 s.
16. (user, "without needing re-researching so much") `references/` holds `faults.md`, `proof.md`, `python.md`, `shell.md`, `typescript.md`, `rust.md`, `csharp.md` and `gdscript.md`, made from the files that "Which research ships in the skill" (`code-cleanup-skill-in-planner.md`) names, each rule with its link and no name of the user's projects.
17. (default) SKILL.md carries every right-hand line of "Planner lines that pull against the skill, and what its text says" and the rules of "Rules for what changes from project to project", both in that file; a ledger row the user rejected is not raised again.
18. (default) The skill lands after part 3: `README.md` says nine skills, `wiki/Features.md` and `CHANGELOG.md` name it, the existing `doc-skills` test asserts the hidden flag, `./install.sh` links it.

## Constraints

- Stack as it is: Bash 3.2, Python 3.9 (3.12 in the six MCP server files), Node, PowerShell and C#. Linters come through `uvx`; no new dependency.
- Work happens in `git worktree`s outside the main clone; a worktree's `./install.sh` never runs with the real HOME.
- Not edited: `settings.json`, `agents/worker.md`, `hooks/usage-guard/`, and `test/quick/` and `test/machine/` with their three files. Left alone: `hooks/usage-guard/test.sh.bak`, `stash@{0}`, `wiki/AI-Tells.md`, branches the worker did not make.
- Guard text stays at line 201 or later of its file and is never reworded to get past the guard.
- `test/ceiling.txt` stays 72. No tag, no release, no judged loop.
- The worker starts no planner, worker or evaluator session; the user's settings deny it.
- `wiki/` is its own repo: after a quoted line changes, `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes` run; commits there are not pushed before shipping.

## Acceptance criteria

A and B pass in every round for the parts that have landed; C from the round the skill lands.

- [ ] Done 1 / R12: `plans/code-read.md` has a section per landed part from part 2 on; every plant has the reader's own line, and every finding ends `fixed in` or `stands:`.
- [ ] Done 1 / R3, R4, R9, R11: ten places from the audits' worst lists, two each of letters A to E, show the fault gone in the code on `main`.
- [ ] Done 2 / R13: `plans/code-tour.md` opens as one page with all seven contents and samples from four parts.
- [ ] Done 2 / R1, R2: `git ls-files` shows each entry file at its old path, the modules of the split tables, `scripts/`, `terminal/`, `install/`, and none of the deleted files.
- [ ] Done 3 / R6, R8: for each part, `diff -r` of `before/` and `after/` shows only lines that stand in `explained.txt`; the old suite has no newly failing test.
- [ ] Done 3 / R7: `test/run` on `main` ends `PASS <n> tests`, n at most 72, with no `skipped:` line for the three linters; a Python line joined with `;` makes it fail.
- [ ] Done 3 / R10: `git log` shows one commit per bug; "Next" holds only the test-speedup line.
- [ ] Done 4 / R5: merged pull requests stand in the work list's order, each with five green jobs; `./install.sh --check` ends `all checks passed`.
- [ ] Done 5 / R14, R18: a plain session asked which skills it can use does not name `code-cleanup`; `README.md` says nine.
- [ ] Done 5 / R16, R17: in the trial folder of the work list's part S, the survey names the language, size and test command, and an ordinary session with the skill's auditor brief names the 6 plants and neither a look-alike nor the rejected row.
- [ ] Done 5 / R15, R17: the evaluator opens a terminal in that trial folder and the user types `claude --agent planner`, then `/code-cleanup`: one question round at most, in under 18 min 53 s, no web search on Python, a ledger and a `plans/PLAN.md` naming the plants and neither a look-alike nor the rejected row.
