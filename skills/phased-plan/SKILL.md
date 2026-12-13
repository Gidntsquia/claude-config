---
name: phased-plan
description: Load when plans/PLAN.md has a `## Phases` section, or when an ask is too big for one plan, as the planner; a worker reads only worker-steps.md beside it, and a phase look only evaluator-steps.md. How a plan is written in phases that all carry the Ask and done-checks, and how each phase is built by a fresh worker session that run-agent starts.
---

# phased-plan

A large ask is still one `plans/PLAN.md`: one Ask, one What to build, one Done when, and a `## Phases` section that
sets the order the requirements are built in and how each phase is checked. Phases are a build order inside one plan,
never one plan per phase, because a planner that sees only its own phase loses the larger goal, and a full plan and
evaluation per phase made the work too slow.

Each phase is built by its own worker session. When a phase passes its checkpoint, the worker commits and records it,
writes what the next phase needs to know, and starts a fresh worker for the next phase through run-agent, then its
session ends.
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

`plan.py brief <n>` puts it together: the whole Ask, What to build, Done when and Facts, then phase <n>, its
requirements and acceptance criteria, the Constraints, the Amendments that name them (or name none), under `## Handed
over by earlier phases` each built phase's notes, and one line per other phase (with its checkpoint, for the last
phase, which reruns them). So no phase is read without the goal it serves, and the brief is the one
thing a fresh worker reads before it builds. `status` refuses a plan that fails `check`. `example-PLAN.md` beside this
file is a phased plan that passes the check once the research file its phase 3 names exists.

## Planner

Write a phased plan when the user asks for phases, stages or milestones, or to use each part as it is done, when the
requirements will not fit the one-piece plan's 900 words, or when a later part can only be specified once an earlier
part exists. Otherwise the plan is one piece, as before.

1. After the refocus (step 3½), sketch the requirement groups you will write in step 5 and split them into 2 to 8
   phases, in the order the worker can build and check them, each ending with something a person can observe working.
2. Ask one AskUserQuestion: "This is big enough to build in phases, a fresh worker session for each, started when the
   phase before passes its check: 1 <name>, 2 <name>, 3 <name>. Build it this way?", with the options "Yes, these
   phases", "Stop after each phase so I can look", "One plan, no phases" and "Change the phases: …"; when the user's words
   name one part to try first ("I want to try the import before you go on"), "Stop after each phase so I can look" is
   replaced by "Stop after <that phase> only". The default is "Yes, these phases", or the stop the user's words ask for
   (to try one part, or to use, try or see each part as it is done), because their words win over your defaults. Quote
   the answer under `## Ask` as `Phases: <answer>`; when the answer was typed and a later round only confirmed your
   reading of it, quote the typed words, not the "Yes".
   When their words already settle both the phases and the stops, ask nothing and quote those words instead, because
   what an answer settles is never asked again.
3. Research once (step 4), with the fact list covering every phase. A phase whose facts only exist once an earlier
   phase is built (the data it produces, the format it settles on, a file the user said they will add once that phase
   works; not the user's own files that exist now) gets the line `- Research: after phase <k>: <the open question>`. Write its requirements now with your best concrete default,
   marked "(assumed)", and you replace the default with what the research found in a phase pass. When research
   already ran after round 1, before there were phases, file its findings by phase as step 4 says when you write the
   plan.
4. A finding only one phase needs goes under a heading in `plans/research/phase-<n>-<slug>.md`, named on that phase's
   Research line and not again in Facts, so the worker opens the depth only for the phase it is building. A finding
   several phases need stays a Facts bullet with its `plans/research/<slug>.md` path, as step 4 says. When every
   finding is one phase's, Facts still holds a line saying so, because the check requires the section.
5. Write PLAN.md in the planner's format with one numbering of requirements for the whole plan, and put `## Phases`
   right after `## Requirements`. A checkpoint names the commands and files the phase itself builds, and starts from
   its own clean state (a fresh data file or folder it names, in a folder git ignores, which phase 1's requirements
   add to `.gitignore` when it is not there), because later phases run it again. When a later phase
   needs something an earlier one must keep (a column, a file, a field), put it in the earlier phase's requirements,
   because each phase's worker sees only one line of the phases after it. When a phase changes what an earlier
   phase's tests or checkpoint rely on (a new network call, a new default output file), its requirements say so, and
   a checkpoint that copies fixtures names the copy command. When the user's own files for a phase exist as the plan
   is written (or will before that phase, as they said), its checkpoint also runs on them and names what it prints
   (counts, exit code), because fixtures written from the plan's words can pass where the user's real data fails.
6. Run `plan.py check` and fix every FAIL line, then reply as step 5 says, the one line naming the file and its phases
   ("plans/PLAN.md written in 3 phases") and the next lines for agent `worker`, prompt `phase 1`, run false, because
   the user reads the plan and starts phase 1; open items still end the reply as round 2 says.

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

1. Run `plan.py brief <n>` (it carries the earlier phases' notes) and read `plans/PLAN.md`, which you rewrite; open
   the code the earlier phases built only where the open question needs it.
2. When the answer is in the repo (a file the earlier phases wrote, a sample of the user's data, what a command
   prints), read it yourself, with read-only commands where you need them (a query, a throwaway one-liner), and note
   where it came from. When what it needs is not there yet (the user's files they
   said they would add), change nothing: say which files and where, and hand off agent `planner`, prompt `phase <n>`,
   with run false, so the user adds them and starts this pass again.
   Send the researcher only what lies outside the repo: that
   phase's open question and the facts it needs, with step 4's budgets. Either way, write the findings to
   `plans/research/phase-<n>-<slug>.md`.
3. Rewrite only phase <n>'s block, the wording of its requirements and its acceptance criteria (the ones that name its
   requirements), keeping the numbers and replacing each "(assumed)" default the findings settle, in either place, with
   what was found and the research file's path in brackets; a default they leave open stays "(assumed)". New
   requirements take the next numbers. The Research line now names the file and heading. Values read from the user's
   own files (names, amounts, accounts) go into a git-ignored file the code reads, never into committed code or test
   fixtures, unless the user said otherwise.
4. Ask the user only when a finding contradicts the Ask, with one question as step 4 says.
5. Leave the plan in place (no archive), run `plan.py check`, and reply as step 5 says, with the lines
   `mcp__run-agent__next` returns for agent `worker`, prompt `phase <n>`, run true, so phase <n>'s worker starts by
   itself as every phase's does. First run `plan.py status`: its `next:` line must name `phase <n>`, else fix the plan
   (a Research line still waiting) before you hand off. The pane is replaced 2 s after that call returns, so write the
   reply's line first and make the call the last thing you do (when the tool is not listed, the Bash fallback from the
   project root takes `--run`). When it answers `running in 2 s`, write nothing more; when it answers `did not start`,
   end with every line it returned, because they are how the user starts phase <n>.

### Replan of a phased plan

A built phase (`plan.py status` shows it passed) keeps its number, name, requirements and requirement numbers, because
the checkpoint records refer to them, and loses its Stop for a look, because its look is over. Rewrite only the phases
not yet built; new requirements take numbers after the last one. When `plans/EVAL.md` asks to change what a built phase
does, the change is a new phase after the built ones, with new requirements. The Ask, What to build and Done when change
only where the user's words in `plans/EVAL.md` change them, and those words go into the Ask as a line of their own, quoted
and dated, so later phases' briefs carry them. Ask the user only about the new or changed parts; the built phases and
the answers they rest on are settled. PLAN.md and EVAL.md are archived as step 5 says; `plans/CHECKPOINTS.md` stays.
Hand off to what `plan.py status` names after the check (usually worker `phase <k>`, the first unbuilt phase), with run
false, so the user reads the new plan before it is built.

### Fix of a failing plan (launch prompt `Fix plans/PLAN.md so plan.py check passes`)

`plan.py status` sends here when the plan fails its check, usually after an edit by hand. Run `plan.py check` and fix
only the lines it fails, in place: no archive and no new questions, because built phases and their records stay. Keep a
built phase's number and name as they are, because its records find it by them. Then
run `plan.py status` and hand off to what its `next:` line names, with run false, so the user sees the plan was fixed.

## Worker

A worker reads `worker-steps.md` beside this file instead of this one, so each phase's fresh session loads only its own
steps. In short: a session builds the one phase `plan.py status` names from `plan.py brief <n>`, runs its checkpoint,
commits, records it with a `--note` for the next phase, and calls `mcp__run-agent__next` as its last action: run true
for the next phase's worker (`phase <k>`) and for a research pass (`planner "phase <k>"`), run false for a look, the
final evaluation or a phase that ended on a blocker.

## Evaluator (launch prompt `phase <n>`)

A look at one phase follows `evaluator-steps.md` beside this file, which is all of the skill the evaluator reads, so a
look costs no more than it must. It judges only the phase's criteria from `plan.py brief <n>`, writes `Phase: <n>,
checkpoint passed <YYYY-MM-DD HH:MM> ET` under its verdict, checks that `plan.py status` reads it, and on `continue`
starts the next phase's worker with run true as its last action. The final evaluation (prompt `.`) judges every
criterion as usual; a checkpoint record in `plans/CHECKPOINTS.md` is the worker's claim, not evidence.
