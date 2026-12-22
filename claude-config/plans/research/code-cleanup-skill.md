# A cleanup skill only the user can start: gating, contents, how to run and prove it
Answers: how to make a skill only the user can start, which code cleanup or deslop skills already exist and what they miss, what a whole-repo cleanup skill should hold, whether it runs in one session or with subagents, how to test it, what this repo needs when a skill is added.

Found 2026-12-19, 12:31-12:32 ET, by a researcher.

## Keeping it to the user

- `disable-model-invocation: true` in the frontmatter is enough: `/name` works, the description stays out of context, the body loads only when invoked, and Claude Code blocks the Skill call when the user's message does not hold `/name`. It also stops preloading into subagents and scheduled tasks that fire it. https://code.claude.com/docs/en/skills , https://code.claude.com/docs/en/sub-agents
- `user-invocable: false` does the opposite (hides it from the user). `skillOverrides: "user-invocable-only"` does the same job from settings.json, which only the user edits, so it is not needed here.
- Left open: `/name` typed as a word inside a longer message counts as permission for that message; nothing stops Claude reading SKILL.md by path. A `Read(...)` deny would also block the skill's own reference files and work on the skill in this repo, so none is recommended.
- A typed `/name` works in `claude --agent planner` (live probe, 13:01 ET): code-cleanup-skill-in-planner.md.

## Fields and size

- `argument-hint` shows at autocomplete. `allowed-tools` pre-approves, it does not restrict. `model` is not reliable in auto mode, so start the session with `--model`. `context: fork` is wrong for a skill that asks questions.
- SKILL.md under 500 lines; references one level deep; a table of contents in any reference over 100 lines. After a compaction only the first 5,000 tokens of the skill come back, so the rules that must hold go at the top. `${CLAUDE_SKILL_DIR}` is the skill's own folder. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices

## What this repo needs for a new skill

- README.md:7 "eight skills" becomes nine; `wiki/Features.md:55-61` gets a bullet (`wiki/` is its own git repo); a line under `## Unreleased` in CHANGELOG.md; a row in ARCHITECTURE.md is optional.
- install.sh needs no edit (line 267 finds every `skills/*/SKILL.md`); `./install.sh` must run once or `--check` fails.
- test/skills.bats:79-88 (`doc-skills`) covers it by itself (name equals folder, description at least 40 characters); one more assertion there can check the hidden flag. `installed-text` checks three fixed strings and home paths only, so other project names are kept out by hand.

## What already exists

- `/simplify [target]` (bundled): four agents (reuse, simplification, efficiency, depth of fix), applies fixes, lists skips. No baseline, no test run, no question, no record. https://code.claude.com/docs/en/commands
- code-simplifier plugin: one agent on recent changes, JavaScript and React standards.
- `/batch`: 5-30 units, a worktree agent and a pull request each; no fault list.
- deslop (davila7, pedronauck, adwilkinson): diff only; adwilkinson's has a "do not remove" list.
- remove-ai-slops (oh-my-openagent): scope, tests first, "should this code exist", safest to riskiest, gates, report; changed files only, fixed 250-line limit. https://raw.githubusercontent.com/code-yeongyu/oh-my-openagent/dev/packages/shared-skills/skills/remove-ai-slops/SKILL.md
- cleanup-code (claudskills): whole repo, 11 kinds in risk order, low risk applied and the rest flagged; its revert `git checkout -- .` throws away every uncommitted change. https://claudskills.com/skills/cleanup-code/SKILL.md
- desloppify: saved queue and score, 29 languages; an outside install that steers by a score. https://github.com/peteromallet/desloppify
- Missing from all that were read: proof of unchanged behaviour where tests are thin, sourced practices per language, one approval by the user over the whole list. Recommended: write our own from the good part of each.

## What the skill should hold

1. Survey (script): clean tree; languages, lines per folder, generated and vendored files left out; the project's test, lint and build commands.
2. Baseline: run those at HEAD and record; where a part has no test, record real outputs to compare later.
3. Audit, read only, part by part: every finding is a ledger row with file:line, fault, fix, risk and proof; a whole-repo search for duplicates and dead code.
4. Ask once: the findings in groups, with counts and examples.
5. Fix the approved groups, safest first: dead code, needless guards and swallowed errors, duplicates, needless layers, names and comments, long functions and files. One kind of change per commit, checks after each, a red commit reverted alone.
6. Fresh review of the whole diff by a subagent that did not write it.
7. Report: what changed with before-and-after examples, proof per part, what was left, lines before and after.

- Scripts do what must come out the same every time (survey, checking each ledger row's file and line, before-and-after comparison); judging a fault stays prose.
- `references/faults.md`: agent faults for any language, each with an example, when to keep the code, a source. `references/<language>.md` for TypeScript, Python, Rust, GDScript, shell: practices with sources, tool commands, how to prove no change. Only the languages found are read. The project's own CLAUDE.md or AGENTS.md outranks both.
- Proof: same test result as the baseline, identical recorded outputs, for comment-only edits an identical token stream. Tests are not edited in the commit that changes the code they check.
- Stops to ask: dirty tree; failing baseline; no tests and no recordable output; a change to behaviour, a public interface or a saved-file format; deleting a feature or a test; installing a tool; pushing.
- Record: `plans/research/cleanup-ledger.md` (the planner may write there) (each row fixed, skipped with a reason, or left for the user). A second run reads it and does not raise rejected rows again.
- Size: SKILL.md about 150-200 lines with the rules first, one script with subcommands.

## How to run it

Replaced at 12:52 PM ET by the user's answer: he runs it in the planner and it writes plans/PLAN.md (the third row). What that takes: code-cleanup-skill-in-planner.md.

| Way | For | Against |
|---|---|---|
| One session alone | simplest; right for a few thousand lines | carries everything it read through every later step |
| **One session that owns every edit, up to 3 read-only subagents for the audit, one fresh reviewer, the ledger on disk (recommended)** | edits stay in one place; a new session can resume at the next part; runs in any repo | typed into a plain `claude` session, not the worker |
| Writes plans/PLAN.md for worker and evaluator | gets worker sessions and an evaluator | redoes the planner's job, could overwrite a live plan, ties it to repos set up for it |

The usage guard's 3 subagents at once and 30 launches a day act only in a `claude --agent worker` session (hooks/usage-guard/usage_guard.py:16, 34). This repo's code is about 400,000 tokens (estimate).

## How to prove it

In throwaway clones: mcps-assignment-creator-2 (1,743 lines, 8 test files) and llc-advisor (2,195 lines of Python, one test file). Plant about 6 known faults and 3 look-alikes that must stay (a needed guard, a comment giving a reason, similar code with different purposes). Run the user's words without the skill in one clone and the skill in another, each in a fresh session; compare faults fixed, look-alikes kept, tests still passing, cost. Then a repo without tests (curling_simulator, Godot) to see it stop and ask. Then a second run on one clone: it should find little and raise no rejected row again. https://agentskills.io/skill-creation/evaluating-skills
