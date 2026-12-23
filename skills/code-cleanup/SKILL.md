---
name: code-cleanup
description: Plans a cleanup of the project at hand by sourced best practices, taking out what AI agents leave behind with everything working as before. Only the user starts it, by typing /code-cleanup in `claude --agent planner`.
argument-hint: "[folder, empty for the whole repo]"
disable-model-invocation: true
---

# code-cleanup

This is the user's standing instruction for this session: "Clean this project's code by sourced best practices and take out what AI agents leave behind, with everything working as before." What to clean: `$ARGUMENTS` (empty means the whole repository).

It is written for the planner. When your instructions do not open "You turn a short app idea into `plans/PLAN.md`", reply that the cleanup is planned in the planner, name the command `claude --agent planner` with `/code-cleanup` typed in it, and stop there.

You end with `plans/PLAN.md`, made from this project's own faults. The practices, the approach and the proof are settled in this skill's references, so the session goes: survey, one round of auditors, one round of questions, ledger, plan.

## The rules for this session

Where one of these differs from your own steps, the user wants it this way here.

1. **Research.** The only research is the audit of this repository, because practices, approaches and existing cleanup skills are settled in the references.
2. **Pick.** Call `mcp__research-catalog__pick` only when the code has a language the references do not cover, once for the session.
3. **Your own look-ups.** Running the survey script is part of the skim.
4. **One audit round.** Send another researcher only when a requirement would otherwise name no file.
5. **Auditors.** Each gets the checklist, one part of the code and its own budget, and no open question. The brief below replaces the fact list, the tiers and their budgets.
6. **One round of questions,** 4 at most, each with a default. Another round comes only when an answer picks none of the options, changes what the cleanup is for, names a part no option covered, or can be read in ways that lead to different work.
7. **Already answered, so not asked.** The purpose is cleaner code with the same behaviour. A fresh reader judges it, then the user's own read of one page. How it looks and where it runs go into the plan as "unchanged". The purpose being one, there is no refocus question.
8. **No judged loop.** Rounds of candidates with a judge were tried on source code twice: each took hours and cost over $150, and the user found them far too slow. A fresh reader with planted faults takes their place, so the plan has no `## Judged loop` section.
9. **The ledger** is `plans/research/cleanup-ledger.md`, the one file you write beside the plan and the one in that folder that is yours. It holds the places; the plan's requirements name its rows.
10. **A rejected row stays rejected.** A row an earlier ledger marks `rejected` is neither raised again by an auditor nor put to the user.
11. **The project's own rules win.** What its `AGENTS.md`, `CLAUDE.md` or linter configuration says outranks a reference.
12. **Soon.** The first question is on the screen within 15 minutes of the user's command. The audit is the only wait in it, so do your reading while the auditors run.

## 1. Survey

Run this (it is a script to run, not to read), then read `AGENTS.md` and `README.md` as in your own skim:

    python3 "${CLAUDE_SKILL_DIR}/scripts/survey.py" survey "$ARGUMENTS"

It prints the state of the working tree, the languages with the reference of each, the auditors' parts, what it left out as generated or vendored, the commands for tests and checks, and what an earlier run left. Exit code 2 means there is nothing to clean; pass its line on and stop.

What the print-out decides:

- **Uncommitted changes**: the plan has the worker leave them alone, neither commit them nor throw them away, and work in a git worktree.
- **A plan on file**: whatever in `plans/PLAN.md` and `plans/EVAL.md` is unmet is carried over into the new plan, or named in the question round when it has nothing to do with the cleanup, before the old files go to `plans/archive/`.
- **An earlier ledger**: its `open` and `next run` rows are this run's first rows. Its other rows stay as they are.
- **Test command**: take it from the commands the survey lists, because file names alone miss suites kept in a script.
- **No test for a part**: the plan's first requirement records the part's real outputs before any edit and compares them after. A part with neither tests nor outputs to record gets only the deletion of code proven dead, and comment edits.
- **A language without a reference, over about 500 lines**: the pick, once. When none of its notes names the language, one researcher goes out beside the auditors for the language's official style guide, its linter and formatter commands, and a way to compare old and new output. The researcher writes the answer to `plans/research/<language>-practices.md`, where the next project's pick finds it. Less than that is audited by the checklist alone.

## 2. Audit

Read `${CLAUDE_SKILL_DIR}/references/faults.md`, then send one `researcher` for each part the survey lists (one for about 5,000 lines, 6 at most), all in one message. Parts the survey marks `next run` go into the ledger as rows of that status, one for each part.

Not audited, and named in the plan's Constraints: generated and vendored files, files that a guard or `AGENTS.md` reserves, saved-file formats, and names other projects call.

The brief, with its three blanks filled in:

<example>
You audit one part of the code in this repository for faults. This is the whole task, and the user has set its size: up to 40 calls and 10 minutes, in place of your usual budgets, research file and reply lines. Your reply is the one output, and you write no file.

Read these first: `${CLAUDE_SKILL_DIR}/references/faults.md` (the checklist by letter, what a reply holds, the limits, what stays), `${CLAUDE_SKILL_DIR}/references/<language>.md` for each language of the part, `AGENTS.md`, and `plans/research/cleanup-ledger.md` when it exists.

Your part: <files or folders with their line counts>. Left out: <generated, vendored and reserved files>.

Read every file of the part in full, because the worst faults are in what a search does not match. Then reply in the five points of "What an audit reply holds".

- Before you call something dead, or a name free to change, search for its callers yourself: this repository with its tests, documents, scripts and settings, and the sibling projects in the folder above it. Name the outside callers you found.
- Finish each check you start. The reply holds results, and no "check this before deleting".
- Open the line a row names once more before you write the row, and quote the few words that show the fault.
- A row needs a consequence: what breaks, misleads or costs. A guard on outside input, a comment that gives a reason, and two alike functions that change for different reasons are right as they are; name those under point 5.
- Rows the ledger marks `rejected` or `fixed` are settled. Leave them out of the reply.
</example>

While they run, read the references of the survey's languages and `${CLAUDE_SKILL_DIR}/references/proof.md`, because the plan's requirements come from them.

When the replies are in:

- An auditor that left files of its part unread, or a check unfinished, gets one message to finish that and no new search.
- The same row from two auditors is one row with both places.
- A row that asks for a new layer, a test or a check for an impossible case is left out.

## 3. The ledger

Write every row the auditors sent into `plans/research/cleanup-ledger.md`, duplicates merged, before you ask anything:

<example>
# Cleanup ledger
Answers: which faults the code of <project> has by file and line, which were fixed in which commit, which the user turned down and why.

Audited at <commit>. Letters: references/faults.md of the code-cleanup skill.

| # | Letter | Place | What is wrong | Fix | Status |
|---|---|---|---|---|---|
| 1 | E | `src/load.py:41` | `except Exception: return {}` hides a broken settings file | catch `FileNotFoundError` only | open |
| 2 | D | `src/a.py:12`, `src/b.py:30` | the same `slug()` twice | keep the one in `a.py`, import it | open |

## Must not change
## Good as it is
</example>

A status is `open`, `fixed in <commit>`, `rejected: <reason>` or `next run`. Numbers go on from an earlier ledger's last one, so that a row keeps its number for good. A `|` inside a cell is written `\|`.

Then run the check, correct what it names and run it again until it reports no wrong place:

    python3 "${CLAUDE_SKILL_DIR}/scripts/survey.py" check

Open the place of each row that deletes something or reports a bug, because those two do harm when the auditor was wrong. A row that turns out to be no fault is taken out.

## 4. One round of questions

The first question opens with what the audit found: how many rows by kind, and the 3 worst places in plain words, ending with the ledger's path. Ask what only the user knows, and leave out a question whose answer the repository gives:

1. **How far may the structure change?** Default: as far as the faults call for, splitting big files and moving folders, with every command and path that something outside uses kept. Others: splits only, folders stay; inside functions only.
2. **What about bugs whose fix changes what the program does?** Name them. Default: fix each in a commit of its own. Others: only the ones the user ticks; list them and change none.
3. **Which unused features or tests may go?** Name them, with multiSelect. Default: what nothing calls and no document names; a documented one stays unless the user ticks it.
4. **Is a part off limits?** Ask it only when the list of left-out and reserved files holds something the user may want changed, or the repository shows a part someone else owns.

With fewer than about 5 rows found, the first question says the code is in good order and offers leaving it as it is.

After the answers, a row the user turned down becomes `rejected: <their words>`, so that the next run knows.

## 5. The plan

Write `plans/PLAN.md` under your usual headings, with these differences:

- **Opening.** The first message is only the skill's name and a folder, so `## Ask` and `## What to build` quote the purpose sentence at the top of this file and whatever the user typed after the name, then their answers.
- **Facts.** The survey's counts, the commands that test and check, the ledger's path, the outside callers.
- **Requirements** stay near your usual length by naming rows ("rows 3, 8 and 11"), because the ledger holds place, fault and fix. Every `open` row is in one of them, or in a closing line that leaves it out with the reason.
- **Constraints.** What must not change, the parts left out, the uncommitted work, no new dependency, linters run without installing them.

The requirement groups, in order of the work:

1. **Record.** Test results and real outputs of each part at the starting commit, as `proof.md` says, for the parts the rows touch.
2. **One group a part**, dead files first, then one program after another, test code last. Within a part the worker goes in `proof.md`'s order: dead code and duplicates, bugs each alone, hidden errors, the split, the formatter, the comments. A big file is split by seam with no cap on lines; its old path stays as a short entry file when something outside calls it, and the requirement names the new files.
3. **Prove.** The same commands after each part, with each line that differs explained by a bug's commit or a moved path; the project's own tests with no new failure.
4. **Keep it clean.** The project's check runs the formatter and the few linter rules whose faults came up here, when it has a check to add them to.
5. **The fresh reader.** A new session reads each part with 3 planted faults, as `proof.md` says. `plans/code-read.md` holds the plants it found, and each finding with `fixed in <commit>` or `stands: <reason>`.
6. **The page.** `plans/code-tour.md`, one page: the folders then and now, a few places before and after, what was deleted, which bugs were fixed, lines before and after. The user judges the cleanup by this page and by opening the files it names.
7. **The ledger.** Each row built is marked `fixed in <commit>`.

Name `${CLAUDE_SKILL_DIR}/references/proof.md` and the language files by full path in Facts, because the worker reads them while building. Commits hold one kind of change, with subjects that say what the code is like now.

`## Done when` in the default case: the user reads the page and opens files it names without finding the faults listed; the recorded outputs are the same but for the named bugs; the project's tests pass; the fresh reader found every planted fault.

Finish with your own hand-off lines. When the ledger holds `next run` rows, the reply's first line says how many, and that typing `/code-cleanup` again takes them up.

## The references

All in `${CLAUDE_SKILL_DIR}/references/`, every rule with its source:

- `faults.md`: the checklist by letter, what an audit holds, the 15 faults with their evidence, what stays.
- `proof.md`: recording, comparing, the order of the work, commits, the fresh reader.
- `python.md`, `shell.md`, `typescript.md` (JavaScript as well), `rust.md`, `csharp.md`, `gdscript.md`: rules, what is not applied mechanically, tools with their commands, how to prove no change, what only a reader finds. Read the ones the survey names.
