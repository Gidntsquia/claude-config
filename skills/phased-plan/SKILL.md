---
name: phased-plan
description: Load when plans/PLAN.md has a `## Phases` section, or when an ask is too big for one plan. How the planner writes one plan in phases that all carry the Ask and done-checks, how each phase is built by a fresh worker session that run-agent starts when the phase before it passes its checkpoint, and how the evaluator looks at one phase.
---

# phased-plan

A large ask is still one `plans/PLAN.md`: one Ask, one What to build, one Done when, and a `## Phases` section that
sets the order the requirements are built in and how each phase is checked. Phases are a build order inside one plan,
never one plan per phase, because a planner that sees only its own phase loses the larger goal, and a full plan and
evaluation per phase made the work too slow.

Each phase is built by its own worker session. When a phase passes its checkpoint, the worker records it, writes what
the next phase needs to know, and starts a fresh worker for the next phase through run-agent, then its session ends.
A fresh session reads one phase's brief instead of carrying every earlier phase's files, commands and output in its
context, which costs fewer tokens and keeps the worker's attention on the phase in hand.

`plan.py`, beside this file, does the mechanical part. Run it from the project root:

```
python3 -I ~/.claude/skills/phased-plan/plan.py check                 # the plan's shape; one FAIL line per problem
python3 -I ~/.claude/skills/phased-plan/plan.py status                # each phase's state, then the next step
python3 -I ~/.claude/skills/phased-plan/plan.py brief <n>             # all a worker reads for phase <n>
python3 -I ~/.claude/skills/phased-plan/plan.py record <n> passed "<what the checkpoint ran and printed>" --note "<for the next phase>"
```

## What carries from one phase's session to the next

A new session starts cold: nothing of the last session's conversation, tool output or reading reaches it. Only files
carry over:

- `plans/PLAN.md`, unchanged by the worker.
- `plans/CHECKPOINTS.md`, which only `plan.py record` writes: each phase's checkpoint result, its evidence and its
  `--note`. A record names its phase's number and name, so after a replan an old phase's records do not count for a new
  one, and a worker that rewrites `plans/WORKER_NOTES.md` loses none.
- The project itself: the code and tests the earlier phases built, committed as the repo's rules say.
- `plans/WORKER_NOTES.md`, the worker's own notes (launch commands, a usage-limit handoff).

`plan.py brief <n>` puts it together: the whole Ask, What to build, Done when, Facts and Constraints, then phase <n>,
its requirements, its acceptance criteria, the Amendments, one line per other phase, and under `## Handed over by
earlier phases` each built phase's note. So no phase is read without the goal it serves, and the brief is the one
thing a fresh worker reads before it builds. `status` refuses a plan that fails `check`. `example-PLAN.md` beside this
file is a phased plan that passes the check.

## Planner

Write a phased plan when the user asks for phases, stages or milestones, or to use each part as it is done, when the
requirements will not fit the one-piece plan's 900 words, or when a later part can only be specified once an earlier
part exists. Otherwise the plan is one piece, as before.

1. After the refocus (step 3½), sketch the requirement groups you will write in step 5 and split them into 2 to 8
   phases, in the order the worker can build and check them, each ending with something a person can observe working.
2. Ask one AskUserQuestion: "This is big enough to build in phases, a fresh worker session for each, started when the
   phase before passes its check: 1 <name>, 2 <name>, 3 <name>. Build it this way?", with the options "Yes, these
   phases", "Stop after each phase so I can look", "One plan, no phases" and "Change the phases: …". The default is
   "Yes, these phases", or "Stop after each phase so I can look" when the user's words ask to use, try or see each part
   as it is done, because their words win over your defaults. Quote the answer under `## Ask` as `Phases: <answer>`.
   When their words already settle both the phases and the stops, ask nothing and quote those words instead, because
   what an answer settles is never asked again.
3. Research once (step 4), with the fact list covering every phase. A phase whose facts only exist once an earlier
   phase is built (the data it produces, the format it settles on; not the user's own files, which exist now) gets the
   line `- Research: after phase <k>: <the open question>`. Write its requirements now with your best concrete default,
   marked "(assumed)", and you replace the default with what the research found in a phase pass.
4. A finding only one phase needs goes under a heading in `plans/research/phase-<n>-<slug>.md`, named on that phase's
   Research line and not again in Facts, so the worker opens the depth only for the phase it is building. A finding
   several phases need stays a Facts bullet with its `plans/research/<slug>.md` path, as step 4 says.
5. Write PLAN.md in the planner's format with one numbering of requirements for the whole plan, and put `## Phases`
   right after `## Requirements`. A checkpoint names the commands and files the phase itself builds.
6. Run `plan.py check` and fix every FAIL line, then reply as step 5 says, the one line naming the file and its phases
   ("plans/PLAN.md written in 3 phases") and the next lines for agent `worker`, prompt `phase 1`; open items still end
   the reply as round 2 says.

```
## Phases
Built in this order, one worker session per phase. The Ask, What to build and Done when above hold for every phase.

### Phase 1: <a name of a few words>
- Serves: done-check 1, 2
- Requirements: 1-4, 7
- Ends with: <what works when the phase is done, one sentence a person can observe>
- Checkpoint: <the commands that show it and what they print>
- Research: plans/research/phase-1-<slug>.md "## <heading>"
- Stop for a look: yes
```

- Every requirement is in exactly one phase, written as numbers and ranges (`1-4, 7`), and every done-check is served by
  at least one phase. A phase's Serves line holds every done-check its requirement groups serve (the `A. …: serves
  done-check 1` lines), and any other done-check it moves toward done.
- The last phase's checkpoint also runs every earlier phase's checkpoint, because a later phase can break an earlier one.
- Research and Stop for a look are left out when they do not apply. Stop for a look is `yes` only on the phases the user
  chose ("Stop after each phase so I can look" means every phase but the last), because each stop costs an evaluator run;
  the last phase never has one, because the final evaluation looks at it.
- Acceptance criteria name the requirements they check (`R4–R5`), so each lands in its phase's brief.
- Each phase's brief is at most 900 words without the Ask, in place of the one-piece cap, so a large plan can be as long
  as its phases need while a worker reads at most 900 words at a time. A requirement is still at most 40 words, its
  `(user, "<label>")` tag not counted.

### Phase pass (launch prompt `phase <n>`)

When `plan.py status` names `planner "phase <n>"`, phase <n>'s research waited on an earlier phase that is now built.

1. Read `plans/PLAN.md`, `plans/CHECKPOINTS.md`, `plans/WORKER_NOTES.md` and what the earlier phases built.
2. Send that phase's open question and the facts it needs to the researcher, with step 4's budgets, and write the
   findings to `plans/research/phase-<n>-<slug>.md`.
3. Rewrite only phase <n>'s block and the wording of its requirements, keeping their numbers and replacing each
   "(assumed)" default with what was found; new requirements take the next numbers. The Research line now names the
   file and heading.
4. Ask the user only when a finding contradicts the Ask, with one question as step 4 says.
5. Leave the plan in place (no archive), run `plan.py check`, and reply as step 5 says, with the lines
   `mcp__run-agent__next` returns for agent `worker`, prompt `phase <n>`, run true, so phase <n>'s worker starts by
   itself as every phase's does.

### Replan of a phased plan

A built phase (`plan.py status` shows it passed) keeps its number, name, requirements and requirement numbers, because
the checkpoint records refer to them, and loses its Stop for a look, because its look is over. Rewrite only the phases
not yet built; new requirements take numbers after the last one. When `plans/EVAL.md` asks to change what a built phase
does, the change is a new phase after the built ones, with new requirements. The Ask, What to build and Done when change
only where the user's words in `plans/EVAL.md` change them. PLAN.md and EVAL.md are archived as step 5 says;
`plans/CHECKPOINTS.md` stays.

## Worker

A session builds one phase, the one `plan.py status` names, whatever phase its launch prompt names, and ends.

1. Run `plan.py status`. When its `next:` line names the evaluator or the planner, end your turn with that agent's next
   lines (the prompt as named), as the hand-off below says. When `next:` is `evaluator "."` and `plans/EVAL.md` is a
   final evaluation (no `Phase:` line) whose verdict is `rerun worker`, fix what it lists first, as your prompt says,
   then end the same way. When `next:` starts with `done:`, every phase is built and the user said ship: there is
   nothing to build, so say so. When status exits 1, the plan fails its check: build nothing and end with the
   planner's next lines, the prompt it names.
2. For `next: phase <n>`, run `plan.py brief <n>` and build that phase's requirements from it. The brief is your plan:
   open `plans/PLAN.md`, a research file or an earlier phase's code only where the brief points you, because what you
   read stays in this session's context until it ends.
3. Run the phase's checkpoint and look at what it printed. When it fails, fix and run it again, in this session; record
   `plan.py record <n> failed "<the error>"` only when you stop with it still failing (a blocker, the usage limit), so
   the next session sees it in `status`.
4. When it passes, record it: `plan.py record <n> passed "<command: what it printed>" --note "<what the next phase
   needs that the code and plan do not say: a command, a file, a choice you made and why>"`. Read the brief's Ask and
   Done when against the result and add one line to `plans/WORKER_NOTES.md`: the phase, the done-checks it moved and
   how, so drift shows at the phase where it starts. Commit as the repo's rules say, so the next session starts from it.
5. Run `plan.py status` and hand off what `next:` names.
6. For `next: phase <n>: fix what plans/EVAL.md lists, then record its checkpoint again`, fix those items, rerun and
   record the checkpoint, and hand off to agent `evaluator`, prompt `phase <n>`.

The hand-off is this session's final message: what is met in this phase, the phases still to build, and the lines the
`mcp__run-agent__next` tool returns for the agent and prompt `next:` names. For `next: phase <n>` the tool's agent is
`worker`, prompt `phase <n>`, with run true, so the next phase's fresh worker starts by itself in this pane and this
session ends; `next: planner "phase <n>"` also takes run true, because that research pass sits between two phases.
When the tool says it could not start the session (no tmux), or the tool is missing and you printed the Bash fallback's
lines, those three lines are how the user starts it. For `evaluator "phase <n>"` and `evaluator "."` run stays false,
because the user chose to look, or is the one who answers. The user asked for these starts by choosing a phased plan.
A `record` takes only the phase in hand or one already built, so a phase waiting on a look or on research cannot be
recorded past. At the usage limit the handoff's Next line names the phase and the requirement in hand ("phase 2: R5
half built").

## Evaluator (launch prompt `phase <n>`)

1. Run `plan.py brief <n>` and `plan.py status`. When status shows no passed checkpoint for phase <n>, write no EVAL.md:
   say the phase is not built yet and end with the next lines for agent `worker`, prompt `.`.
2. Judge only that phase's criteria, the ones the brief lists under the phase, the Amendments that name its
   requirements, and the Ask inside one item as usual; later phases are not built yet, so they get no check and no
   question.
3. Write `plans/EVAL.md` as usual, with the verdict `continue` when every criterion of the phase passes (else `rerun
   worker` or `replan` as usual), and the line `Phase: <n>, checkpoint passed <time> ET` in the place the format gives
   it, with the date and time `plan.py status` shows for that phase (`2026-12-13 15:04`), because the worker's status
   reads it to know which checkpoint you looked at.
4. End with the lines `mcp__run-agent__next` returns for agent `worker`, prompt `.`: for `continue` with run true, so
   the next phase's fresh worker starts as soon as the user's look is written down, and for `rerun worker` with run
   false, so the user reads the eval first; for `replan`, as usual.

A phase look on the phone takes both words: `phase <n> phone`. The final evaluation (prompt `.`) judges every criterion as
usual; a checkpoint record in `plans/CHECKPOINTS.md` is the worker's claim, not evidence.
