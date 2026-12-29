# Working on this repo

This file is for sessions inside this clone. The root `CLAUDE.md` is something else: it installs into every user's
`~/.claude`.

## The planner, worker and evaluator

Three `claude --agent <name>` sessions build this repo, passing files in the gitignored `plans/`:

- planner turns what you ask for into `plans/PLAN.md`, a spec with acceptance criteria.
- worker builds it, records what it saw in `plans/WORKER_NOTES.md`; what you say to it outranks the plan.
- evaluator runs the result, asks you whether it works and writes `plans/EVAL.md`; the worker fixes what it lists.

Hand-off rules: `agents/USAGE.txt`.

## Before you change anything

- What exists and where new work goes: `ARCHITECTURE.md` (with the decisions that still hold and what is next).
- The tests, on one page: `TESTING.md`.

## Every change

`test/run` is the full run: it ends `PASS <n> tests` and saves its output in `test/results/last-run.log`. While fixing
one thing, `test/run --test "<words of the test's name>"` runs only that.

- Add a test only for a bug that reached a real machine or a branch the change adds, and extend an existing test
  before adding one. The line above a new test says which: `# why: bug <commit or issue>` or
  `# why: branch <file:function>`.
- Delete a test freely, and say why in the commit.
- `test/ceiling.txt` is the most tests the suite may have. Only the user raises it.
- The evaluator reports the last line of `test/results/last-run.log` (`tests: <n> of <c>; added ..., deleted ..., ceiling ...`). A
  ceiling raised without the user asking for it is a fail.

A new part, folder or decision goes into `ARCHITECTURE.md`; add a `CHANGELOG.md` line under `## Unreleased`.

@../AGENTS.md
