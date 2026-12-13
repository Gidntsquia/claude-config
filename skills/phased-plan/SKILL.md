---
name: phased-plan
description: Load when plans/PLAN.md has a `## Phases` section, or when an ask is too big for one plan. How the planner writes one plan in phases that all carry the Ask and done-checks, how the worker builds the phases in one run with a checkpoint after each, and how the evaluator looks at one phase.
---

# phased-plan

A large ask is still one `plans/PLAN.md`: one Ask, one What to build, one Done when, and a `## Phases` section that
sets the order the requirements are built in and how each phase is checked. Phases are a build order inside one plan,
never one plan per phase, because a planner that sees only its own phase loses the larger goal, and a full plan and
evaluation per phase made the work too slow.

`plan.py`, beside this file, does the mechanical part. Run it from the project root:

```
python3 -I ~/.claude/skills/phased-plan/plan.py check                 # the plan's shape; one FAIL line per problem
python3 -I ~/.claude/skills/phased-plan/plan.py status                # each phase's state, then the next step
python3 -I ~/.claude/skills/phased-plan/plan.py brief <n>             # what a worker reads for phase <n>
python3 -I ~/.claude/skills/phased-plan/plan.py record <n> passed "<what the checkpoint ran and printed>"
```

A brief holds the whole Ask, What to build, Done when, Facts and Constraints, then that phase, its requirements, its
acceptance criteria, the Amendments and one line per other phase, so no phase is read without the goal it serves.
`example-PLAN.md` beside this file is a phased plan that passes the check.

## Planner

Write a phased plan when the user asks for phases, stages or milestones, when the requirements will not fit the
one-piece plan's 900 words, or when a later part can only be specified once an earlier part exists. Otherwise the plan
is one piece, as before.

1. After the refocus (step 3½), split the requirement groups into 2 to 8 phases, in the order the worker can build and
   check them, each ending with something a person can observe working.
2. Ask one AskUserQuestion: "This is big enough to build in phases: 1 <name>, 2 <name>, 3 <name>. Build it in this
   order, with a check after each?", with the options "Yes, these phases" (default), "Stop after each phase so I can
   look", "One plan, no phases" and "Change the phases: …". Quote the answer under `## Ask` as `Phases: <answer>`.
3. Research once (step 4), with the fact list covering every phase. A phase whose facts only exist once an earlier
   phase is built (the data it produces, the format it settles on) gets the line `- Research: after phase <k>:
   <the open question>`, and you research it later in a phase pass.
4. Write each phase's longer findings to `plans/research/phase-<n>-<slug>.md` under a heading, and name the file and
   heading on that phase's Research line, so the worker opens the depth only for the phase it is building.
5. Write PLAN.md in the planner's format with one numbering of requirements for the whole plan, and put `## Phases`
   right after `## Requirements`.
6. Run `plan.py check` and fix every FAIL line, then reply as step 5 says, with the first line "Plan written in <N>
   phases".

```
## Phases
Built in this order. The Ask, What to build and Done when above hold for every phase.

### Phase 1: <a name of a few words>
- Serves: done-check 1, 2
- Requirements: 1-4, 7
- Ends with: <what works when the phase is done, one sentence a person can observe>
- Checkpoint: <the commands that show it and what they print>
- Research: plans/research/phase-1-<slug>.md "## <heading>"
- Stop for a look: yes
```

- Every requirement is in exactly one phase, and every done-check is served by at least one phase; a phase serves a
  done-check when it moves it toward done.
- The last phase's checkpoint also runs every earlier phase's checkpoint, because a later phase can break an earlier one.
- Research and Stop for a look are left out when they do not apply. Stop for a look is `yes` only on the phases the user
  chose ("Stop after each phase so I can look" means every phase but the last), because each stop costs an evaluator run;
  the last phase never has one, because the final evaluation looks at it.
- Acceptance criteria name the requirements they check (`R4–R5`), so each lands in its phase's brief.
- Each phase's brief is at most 900 words without the Ask, in place of the one-piece cap, so a large plan can be as long
  as its phases need while a worker reads at most 900 words at a time.

### Phase pass (launch prompt `phase <n>`)

When `plan.py status` names `planner "phase <n>"`, phase <n>'s research waited on an earlier phase that is now built.

1. Read `plans/PLAN.md`, `plans/WORKER_NOTES.md` and what the earlier phases built.
2. Send that phase's open question and the facts it needs to the researcher, with step 4's budgets, and write the
   findings to `plans/research/phase-<n>-<slug>.md`.
3. Rewrite only phase <n>'s block and the wording of its requirements, keeping their numbers; new requirements take the
   next numbers. The Research line now names the file and heading.
4. Ask the user only when a finding contradicts the Ask, with one question as step 4 says.
5. Leave the plan in place (no archive), run `plan.py check`, and reply as step 5 says (agent `worker`, prompt `.`).

### Replan of a phased plan

A built phase (its last checkpoint record in `plans/WORKER_NOTES.md` says passed) keeps its number, name, requirements and
requirement numbers, because the worker's records refer to them. Rewrite only the phases not yet built; new requirements
take numbers after the last one. The Ask, What to build and Done when change only where the user's words in
`plans/EVAL.md` change them. The old plan is still archived as step 5 says.

## Worker

1. Run `plan.py status`. When its `next:` line names the evaluator or the planner, end your turn with that agent's next
   lines (the prompt as named).
2. For `next: phase <n>`, run `plan.py brief <n>` and build that phase's requirements from it.
3. Run the phase's checkpoint, look at what it printed, and record it: `plan.py record <n> passed "<command: what it
   printed>"`, or `failed` with the error, which makes the failure the next thing you fix in this phase.
4. Read the brief's Ask and Done when against the result and add one line under the record in `plans/WORKER_NOTES.md`:
   the done-checks this phase moved and how, so drift shows at the phase where it starts.
5. Run `plan.py status` again and go on with what `next:` names, in the same turn.
6. For `next: phase <n>: fix what plans/EVAL.md lists, then record its checkpoint again`, fix those items, rerun and
   record the checkpoint, and end with the next lines for agent `evaluator`, prompt `phase <n>`.

Your turn also ends, as a final message, when `next:` names `evaluator "phase <n>"` or `planner "phase <n>"`: say
what is met in the built phases, name the phases still to build, and end with that agent's next lines. `next: evaluator "."` means every phase is built: finish with the usual final message. At the usage limit the
handoff's Next line names the phase and the requirement in hand ("phase 2: R5 half built").

## Evaluator (launch prompt `phase <n>`)

1. Run `plan.py brief <n>` and `plan.py status`. Judge only that phase's criteria, the ones the brief lists, and the Ask
   inside one item as usual; later phases are not built yet, so they get no check and no question.
2. Write `plans/EVAL.md` as usual, with the verdict `continue` when every criterion of the phase passes (else `rerun
   worker` or `replan` as usual), and the line `Phase: <n>, checkpoint passed <time> ET` in the place the format gives it, with
   the time `plan.py status` shows for that phase, because the worker's status reads it to know which checkpoint you looked at.
3. End with the next lines for agent `worker`, prompt `.`.

A phase look on the phone takes both words: `phase <n> phone`. The final evaluation (prompt `.`) judges every criterion as
usual; a checkpoint record in `plans/WORKER_NOTES.md` is the worker's claim, not evidence.
