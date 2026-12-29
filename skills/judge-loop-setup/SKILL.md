---
name: judge-loop-setup
description: When a plan gets a "## Judged loop" section and what the planner writes in it (mode, time limit, lines). Only the planner reads this file, by path, when a result is judged by looking or reading or by one fixed number; nothing else loads it.
disable-model-invocation: true
---

# judge-loop-setup

A `## Judged loop` section in `plans/PLAN.md` switches on the worker's build-judge-keep-best loop, which improves the result in rounds of 3 candidates until it passes or the time limit ends it. This file says when you, the planner, write that section and what goes in it. Running the loop is the worker's, from `~/.claude/skills/judge-loop/SKILL.md`, which you leave unread.

## Which mode

- Mode `judge`: the user will judge the result by looking at it or reading it, no test or number decides it, and a judge can perceive it as files (pictures, text). Fresh judges then score each candidate against the user's description.
- Mode `number`: a fixed number decides it (a time, a size, a rate), so a command prints the score and no judge runs.
- Neither holds: leave the section out, because a loop without a score that means something keeps whichever candidate came first.

## Judge mode: the pilot comes first

Read `~/.claude/skills/judge-loop-pilot/SKILL.md` in full before you write a judge-mode plan, because by default that plan is a pilot and the section waits for the user's words on it. That file says what the pilot plan holds, when to skip it and how the user's words become the section's `Rejected:` and `Accepted:` lines. Number mode has no pilot: go on to the time limit.

## The time limit

Before writing the section, ask the user for the time limit in an AskUserQuestion menu whose options give the expected cost and minutes per round, because the loop spends both until it passes or the limit ends it:

- A round in judge mode starts 12 judge sessions and has cost about $11; $72 is its ceiling, because the script caps each session at $6.
- A round in number mode starts none.
- The worker's own building comes on top in both.
- The minutes are three runs of `Capture:` or `Metric:`, one of `Guard:`, the judging and the building. Take them from the findings or an earlier run, and say so when they are a guess.

An answer declining the loop means no section.

## The section's lines

Write one per line as `Name: value`, with these names exactly, because the worker's script reads the section by them:

- `Mode:` `judge` or `number`.
- `Wanted:` (judge mode) the user's own words for the result, verbatim, because each judge is given this line and nothing else of the plan.
- `Capture:` a command that writes the files to be judged into `$LOOP_OUT`. For a game or a simulation it starts just before the moment to be judged, in place of a whole play, because it runs for every candidate.
- `Guard:` a command that exits 0 before a candidate is kept, such as one short test. It is a line of this section only: a plan with no `## Judged loop` section gets no `Guard:` line and no `guard.sh`, and the command takes under 60 seconds, because a round waits on it before it keeps a candidate.
- `Time limit:` the user's answer, such as `2h`.
- `References:` where there are any, the paths of what the result is compared with.
- `Metric:` (number mode) a command that prints the number, on the smallest fixed sample whose repeat runs agree, because it runs for every candidate.
- `Direction:` (number mode) `lower` or `higher`.
- `Target:` (number mode) the number that passes.

Judge mode's `Rejected:` and `Accepted:` lines follow them, one per path, as the pilot file describes.
