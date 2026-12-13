# phased-plan: the worker's steps

A plan with a `## Phases` section is built one phase per session. This session builds one phase, the one `plan.py
status` names (whatever its launch prompt says), then starts a fresh worker for the next phase through run-agent and
ends, so no session carries the earlier phases' files and output. This file is all of the `phased-plan` skill a worker
needs: do not load `SKILL.md`. Run every command from the project root, the folder that holds `plans/`.

```
python3 -I ~/.claude/skills/phased-plan/plan.py status                # each phase's state, then the next step
python3 -I ~/.claude/skills/phased-plan/plan.py brief <n>             # all you read for phase <n>
python3 -I ~/.claude/skills/phased-plan/plan.py record <n> passed "<what the checkpoint ran and printed>" --note "<for the next phase>"
```

## What your instructions mean here

- "Every acceptance criterion" means the phase's own, the ones its brief lists. Later phases are the next sessions'
  work, not unmet items: your final message names them as still to build. A fix of a final evaluation (an EVAL.md
  with no `Phase:` line) is judged on every criterion again.
- `plans/EVAL.md` is acted on only when `status` points to it with a fix line. A look's `continue` is settled history.
- `plans/WORKER_NOTES.md` keeps one `## Launch` section and gets one short section per phase (step 4); a doubt for the
  evaluator goes on a `For the evaluator:` line inside it. A `## Stopped at usage limit` or `## Waiting` section
  followed by a later phase's section is history.
- The checkpoint's fixture files are the plan's own check, not a stand-in for the user's real data. One the plan names
  that does not exist yet is yours to write by hand from the plan's words, before the code runs on it, never from the
  code's own output, which would check nothing.
- Nothing else reaches the next session: what it needs goes in the code, its commits and the record's `--note`.
- When git tracks `plans/` (`git check-ignore -q plans/PLAN.md` fails), add `plans/WORKER_NOTES.md` to the phase's
  commit and, after the record, commit `plans/CHECKPOINTS.md` (which the record writes) on its own; otherwise leave
  `plans/` out, as your instructions say.
- A defect you know of inside one of the phase's criteria leaves that criterion unmet: fix it, or end on it as a
  blocker (step 3), never pass the phase with it as a `For the evaluator:` line.
- `AGENTS.md` and `CLAUDE.md` are read when present; with neither, a commit gets a short message plus any trailer
  your instructions add.
- Your final message's closing lines: the hand-off below says when it has them.

## Steps

1. Run `plan.py status`. Then, by its last line:
   - `next: phase <n>`: steps 2 to 5.
   - `next: phase <n>: fix what plans/EVAL.md lists, then record its checkpoint again`: run `plan.py brief <n>` (it
     holds the phase's criteria and any amendment the look added), fix the items (open the phase's research file only when an item needs it), then steps 3 to 5 with the heading
     `## Phase <n> (<name>) fix — <time> ET`. When a fix adds to the checkpoint's fixture, say in that section and
     the `--note` what the checkpoint now prints beyond what EVAL.md quoted, and name any earlier `For the evaluator:`
     line the fix settles. Status then names `evaluator "phase <n>"`, or `evaluator "phase <n> phone"`
     when the user looked on the phone.
   - `next: fix: what plans/EVAL.md lists, then record the phase each fix belongs to`: the final evaluation sent work
     back. Read `plans/EVAL.md`; each item names a requirement or an amendment of one, and the phase that lists that
     requirement is the item's phase (an item that names none belongs to the phase whose `Ends with` covers it, else
     the last phase): run `plan.py brief <n>` for it (its criteria, amendments and checkpoint). Run the
     checkpoints of the phases whose code you will touch before you change anything, fix each item, run them again and
     compare. Then append one `## Final evaluation fix — <time> ET` section to `plans/WORKER_NOTES.md` (naming any
     `For the evaluator:` line it settles), commit, and record each item's phase (`record <n> passed`). Status then
     names `evaluator "."`. When you end on a blocker instead, record it failed and hand off agent `worker`, prompt
     `.`, with run false.
   - `next: evaluator ...` or `next: planner ...`: build nothing; hand off to that agent with the prompt it names.
   - When `next:` starts with `done:`, every phase is built and the user said ship: say so, and hand off nothing.
   - When status exits 1, the plan fails its check: build nothing and hand off to the planner with the prompt it names.
2. Run `plan.py brief <n>` and build that phase from it. The brief is your plan: open `plans/PLAN.md`, a research file
   or an earlier phase's code only where the brief points you, because what you read stays in context.
3. Run the phase's checkpoint (when it says earlier checkpoints print as before, run those before you change anything
   and compare with that output, not with older records). When it fails, fix it and run it again. Only when you end on a blocker (a command you
   ran and the error it gave), record `plan.py record <n> failed "<the command: the error>"`: `status` then prints a
   `blocked:` line, and the next session for that phase is the user's to start.
4. When it passes, read the brief's Ask and Done when against the result, and append (`cat >>`, so the earlier phases'
   sections stay unread; to edit `## Launch`, read only it: `sed -n '/^## Launch/,/^## [^L]/p'`) to
   `plans/WORKER_NOTES.md` a section `## Phase <n> (<name>) — <time> ET` with a line or two on the done-checks it
   moved; write the `## Launch` section when there is none, else edit it in place when the phase adds a page or
   command or makes a line in it wrong. Commit as the repo's rules say, then record: `plan.py record <n> passed
   "<command: what it printed>" --note "<what the next phase needs that the code and plan do not say: a command, a
   file, a choice and why, a departure from the Constraints, a doubt left for the evaluator>"`. Commit first, because
   a passed record tells the next session the code is there. After a fix round the record adds an `answers
   evaluation:` line by itself: it ties the record to the evaluation it answers; leave it as written.
5. Run `plan.py status` and hand off to what its `next:` line names.

At the usage limit, your instructions' usage-limit handoff replaces these steps: record nothing, and its Next line names
the phase and the requirement in hand ("phase 2: R5 half built").

## The hand-off

Your final message says what is met in this phase and which phases are still to build. Before a look (`evaluator
"phase <n>"`) or the final evaluation (`evaluator "."`) it also gives the command that runs what was built on the
user's own data, because trying it is why they chose to look.

`run` is true for `phase <n>` (agent `worker`) and for `planner "phase <n>"`, so the next session starts by itself in
this pane; the user asked for that by choosing a phased plan. It is false when `status` printed `blocked:` or still
names the phase you were given (it did not pass, and a fresh worker would only retry it unseen). `run` stays false for
`evaluator "phase <n>"` and `evaluator "."`, because the user looks or answers there, and for a plan that fails its
check. With run false, the message ends with the lines the call returns, as returned.

With run true, the pane is replaced 2 s after the call returns, so nothing after the call is sure to happen:

1. Finish everything first: the notes, the commit, the record, and stop anything you started.
2. Write the final message's text, then call `mcp__run-agent__next` as the last thing you do. When the tool is not
   listed, load it with ToolSearch (`select:mcp__run-agent__next`); only when that finds nothing, run the Bash
   fallback as a standalone command, which does the same:
   `~/.claude/skills/run-agent/scripts/run-agent.sh --next <agent> "<prompt>" --run` (without `--run` when run is
   false, as for a look: `--next evaluator "phase 1"`, which only prints the lines and starts nothing).
3. When it answers `running in 2 s: ...`, you are done: write nothing more. When it answers `did not start: ...`, end
   with every line it returned, `did not start` included: they are how the user starts the next phase.
