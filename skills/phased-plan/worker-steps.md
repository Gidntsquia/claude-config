# phased-plan: the worker's steps

A plan with a `## Phases` section is built one phase per session. This session builds one phase, the one `plan.py
status` names, whatever phase its launch prompt names, and then starts a fresh worker for the next phase through
run-agent and ends. A fresh session reads one phase's brief instead of carrying every earlier phase's files, commands
and output, which costs fewer tokens. This file is all of the `phased-plan` skill (`SKILL.md` beside it) a worker
needs; the rest is for the planner and the evaluator, so do not load the skill itself. Run every command here from the
project root, the folder that holds `plans/`.

```
python3 -I ~/.claude/skills/phased-plan/plan.py status                # each phase's state, then the next step
python3 -I ~/.claude/skills/phased-plan/plan.py brief <n>             # all you read for phase <n>
python3 -I ~/.claude/skills/phased-plan/plan.py record <n> passed "<what the checkpoint ran and printed>" --note "<for the next phase>"
```

## What your instructions mean in a phase's session

- The acceptance criteria are the phase's, the ones the brief lists under it. "Every acceptance criterion" in your
  instructions means those; the phases still to build are the next sessions' work, not unmet items of yours, and
  your final message names them as still to build. When you fix a final evaluation (one with no `Phase:` line), the
  criteria are every criterion in the plan again.
- `plans/EVAL.md` is acted on only when `status` points to it: a `next: phase <n>: fix what plans/EVAL.md lists` line,
  or a final evaluation (no `Phase:` line) whose verdict is `rerun worker`. A look's `continue` is settled history.
- `plans/WORKER_NOTES.md` keeps one `## Launch` section (how to start the project, updated as phases add to it) and
  gets one short section per phase (step 4), with any doubt for the evaluator on a `For the evaluator:` line inside it;
  earlier sections stay. A `## Stopped at usage limit` or `## Waiting` section followed by a later phase's section is
  history.
- The checkpoint's named fixture files (sample inputs the plan names) are the plan's own check, not a stand-in for the
  real thing; the check on the user's real data is the user's look, or the final evaluation.
- Nothing else reaches the next session: what it needs goes in the record's `--note`, the code and its commits.
- Your instructions' final message "ends with the lines" the next-step tool returns; in a phase's session, the hand-off
  below says when it does.
- When git tracks `plans/` (`git check-ignore -q plans/PLAN.md` fails), add `plans/WORKER_NOTES.md` and
  `plans/CHECKPOINTS.md` to the phase's commit, so the earlier phases' records are committed with the next phase's;
  otherwise leave `plans/` out, as your instructions say.

## Steps

1. Run `plan.py status`. Then, by its last line:
   - `next: phase <n>`: steps 2 to 5.
   - `next: phase <n>: fix what plans/EVAL.md lists, then record its checkpoint again`: run `plan.py brief <n>` (it holds
     the phase's criteria and any amendment the look added), fix those items, rerun and record the checkpoint as in
     steps 3 and 4 with the heading `## Phase <n> (<name>) fix — <time> ET`, and hand off to what status then names:
     `evaluator "phase <n>"`, or `evaluator "phase <n> phone"` when the user looked on the phone.
   - `next: evaluator ...` or `next: planner ...`: build nothing; hand off to that agent with the prompt it names. When it is
     `evaluator "."` and `plans/EVAL.md` is a final evaluation whose verdict is `rerun worker`, fix what it lists
     first, as your instructions say, then hand off the same way.
   - When `next:` starts with `done:`, every phase is built and the user said ship. There is nothing to build: say so.
   - When status exits 1, the plan fails its check: build nothing and hand off to the planner with the prompt it names.
2. Run `plan.py brief <n>` and build that phase's requirements from it. The brief is your plan: open `plans/PLAN.md`,
   a research file or an earlier phase's code only where the brief points you, because what you read stays in this
   session's context until it ends.
3. Run the phase's checkpoint and look at what it printed. When it fails, fix it and run it again, in this session.
   Record `plan.py record <n> failed "<the command: the error>"` only when you end with a blocker (a command you ran
   and the error it gave). Then hand off `phase <n>` with run false: `status` prints a `blocked:` line, and the next
   session for that phase is the user's to start once the blocker is cleared, so fresh workers never retry it unseen.
   A session that starts on a phase whose last record failed builds it as usual.
4. When it passes, read the brief's Ask and Done when against the result and append to `plans/WORKER_NOTES.md` a
   section `## Phase <n> (<name>) — <time> ET` with a line or two: the done-checks it moved and how, so drift shows at
   the phase where it starts. When this phase adds a page or a command to launch, update `## Launch` too. Commit as the repo's rules say, then record it: `plan.py record <n> passed "<command:
   what it printed>" --note "<what the next phase needs that the code and plan do not say: a command, a file, a choice
   you made and why, anything you did differently from the Constraints, a doubt you left for the evaluator>"`. Commit first, because a passed record tells the next session the code is there.
5. Run `plan.py status` and hand off to what its `next:` line names.

At the usage limit, your instructions' usage-limit handoff replaces these steps: record nothing, and its Next line names
the phase and the requirement in hand ("phase 2: R5 half built").

## The hand-off

The hand-off is this session's final message: what is met in this phase and the phases still to build. With run
false it ends with the lines `mcp__run-agent__next` returns, as returned; with run true it holds none of them, because
the call comes after the text (step 2 below). Before a look (`evaluator "phase <n>"`) it also gives the command that runs the phase
on the user's own data, because trying it is why they chose to look. `run` is true for `phase <n>` (agent `worker`), unless `status` printed a `blocked:`
line or `next:` still names the phase you were given (it did not pass, so a fresh worker would only retry it unseen),
and for `planner "phase <n>"`, so the next session starts by itself in this pane; the user asked for these starts by choosing a phased plan. `run` stays
false for `evaluator "phase <n>"` and `evaluator "."`, because the user chose to look, or is the one who answers, and
for the planner's fix of a failing plan.

With run true, this pane is replaced 2 s after the call returns, so anything after the call may never happen:

1. Finish everything first: the WORKER_NOTES section, the commit, the record, and stop anything you started.
2. Write the final message's text (what is met, the phases still to build), then call `mcp__run-agent__next` as the
   last thing you do. When the tool is not listed, load it with ToolSearch (`select:mcp__run-agent__next`); only when
   that finds nothing, run the Bash fallback as a standalone command from the project root, which does the same:
   `~/.claude/skills/run-agent/scripts/run-agent.sh --next worker "phase <k>" --run` (the next session starts in the
   folder it is run from).
3. When it answers `running in 2 s: ...`, you are done: write nothing more. When it answers `did not start: ...`, end
   with every line it returned, `did not start` included: they are how the user starts the next phase.

A `record` takes only the phase in hand or one already built, so a phase waiting on a look or on research cannot be
recorded past.
