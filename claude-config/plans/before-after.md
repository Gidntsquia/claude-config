# Before and after: the agent text of the human-judgement trial patch

Each heading gives the words on 2026-12-13, in the rewording of 2026-12-14, and now.

<!-- part -->
## Planner: the pilot (75 / 193 / 138 words)

**2026-12-13:**

> • Mode `judge`, pilot first: when no `plans/EVAL.md` carries the user's verdict on this result, the plan has no `## Judged loop` and the time-limit question is not asked, because judges are calibrated on what the user has rejected or accepted, and before a first result there is none. That pilot plan requires one first attempt, with its files to be judged written to `plans/pilot/`, and its `## Ask` says a judged loop follows the eval.

**New:**

> • A judge-mode plan is a pilot plan until `plans/EVAL.md` holds the user's words on a pilot under `User said`, because `check` holds the judges to what the user rejected or accepted and nothing of this result is judged yet. Its one requirement builds a first attempt into the pilot folder, and its `## Ask` says a judged loop follows the eval; the section and the time-limit question wait for the replan.
>
>     • The pilot folder is `plans/pilot/` by default, because the loop's script owns `plans/loop/`; name another folder when the project already keeps its attempts in one.
>
>     • Skip the pilot when the user's answers name a path they rejected or accepted, or say to skip it, and write the section at once by steps 2 and 3, one `Rejected:` or `Accepted:` line per named path with the user's words.

<!-- part -->
## Planner: carrying the user's words on the pilot (62 / 78 / 46 words)

**2026-12-13:**

> • Mode `judge`, carrying the verdict: on a replan whose EVAL quotes the user's verdict on the pilot, the section gets the line `Rejected: plans/pilot | <words>` or `Accepted: plans/pilot | <words>`, the words verbatim from the EVAL, because every judge is given them and must fail what the user rejected. Then the time-limit question is asked and the section written as below.

**New:**

> • On the replan that follows the pilot's eval, write the section in these steps:
>
>     ⁠1. Add a `Rejected:` or `Accepted:` line for the pilot folder, as the words under `User said` in `plans/EVAL.md` reject or accept the pilot, with those words copied, because every judge reads them.

<!-- part -->
## Planner: labelling the references (72 / 237 / 153 words)

**2026-12-13:**

> • Mode `judge`, labelling the references: before the time-limit question, one AskUserQuestion round names each reference picture by its path with the researcher's one-sentence description, 4 pictures a round, with the options "This is it", "Not this" and "Unsure". "This is it" writes `Accepted: <path> | This is it`, "Not this" writes `Rejected: <path> | Not this`, a typed answer replaces the words, and "Unsure" writes no line. Every picture stays under `References:`.

**New:**

> ⁠2. When the section will list `References:`, ask one question for each path under it.
>
>     • A question names the path, says in one sentence what its fact-list line says it shows, and offers "This is it", "Not this" and "Unsure".
>
>     • "This is it" adds `Accepted: <path> | This is it`.
>
>     • "Not this" is followed by one question on what is wrong with that reference, with its likely faults as options, and the answer becomes the words of its `Rejected:` line, because "Not this" alone gives a judge nothing to look for.
>
>     • "Unsure" adds no line, because a guessed label holds the judges to a choice the user did not make.
>
>     • A typed answer gives its line the user's words once its reading is confirmed as "Rounds" describes.
>
>     • Every path stays under `References:`, labelled or not, because the judges compare the result with it either way.
>
> ⁠3. Ask the time-limit question below, then write the lines.

<!-- part -->
## Planner: the form of the lines (11 / 35 / 17 words)

**2026-12-13:**

> Judge mode's `Rejected:` and `Accepted:` lines follow them, one per item.

**New:**

> • Judge mode's `Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines follow them, one per path.

<!-- part -->
## SKILL.md: the user's anchors (75 / 104 / 78 words)

**2026-12-13:**

> The plan's `Rejected:` and `Accepted:` lines are the user's own anchors, and `check` makes them: it copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), n being the line's place among those lines. Never write, edit or delete those lines or copies, because they are the user's judgement and the judges are held to it. A path that is not there ends `check` with `check: missing: <path>` (exit 2).

**New:**

> The plan's `Rejected:` and `Accepted:` lines are the user's anchors, and `check` makes them: it copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), n being the line's place among those lines. Leave the lines and the copies as they are, because they are the user's judgement; a change to one comes from the user, through the plan. A path that is not there ends `check` with `check: missing: <path>` (exit 2).

<!-- part -->
## SKILL.md: a changed line (19 / 42 / 19 words)

**2026-12-13:**

> The `Rejected:` and `Accepted:` lines are frozen with them, and a changed line stops the loop the same way.

**New:**

> Unchanged from 2026-12-13.

<!-- part -->
## SKILL.md: what status prints (21 / 31 / 25 words)

**2026-12-13:**

> `judge-loop.py status` prints the round, the kept best and the time used, and ends with `person anchors: <r> rejected, <a> accepted`.

**New:**

> `judge-loop.py status` prints the round, the kept best and the time used, and ends with the user's anchors as `person anchors: <r> rejected, <a> accepted`.

<!-- part -->
## SKILL.md: what a judge's first turn lists (53 / 74 / 60 words)

**2026-12-13:**

> • After the references, a judge's first turn lists every `Rejected:` and `Accepted:` item with its label, its files and the user's words, word for word (the `=== PERSON` section of each prompt is the text above them). When the set being judged is one of those anchors, its own item is left out.

**New:**

> • After the references, a judge's first turn lists every `Rejected:` and `Accepted:` path with its label, its files and the user's words, word for word (the `=== PERSON` section of each prompt is the text above them). When the set being judged is one of those anchors and is not also listed under `References:`, its own entry is left out.

<!-- part -->
## judge.txt: the examples section (54 / 64 / 64 words)

**2026-12-13:**

> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Judge the work itself: a difference counts when the work shows it.

**New:**

> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Report a difference where the work itself shows it, because the examples explain the description and are not the work being judged.

<!-- part -->
## filter.txt: the examples section (54 / 67 / 67 words)

**2026-12-13:**

> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Judge the work itself: a difference counts when the work shows it.

**New:**

> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Confirm a claim where the work itself shows what the claim says, because the examples explain the description and are not the work being checked.

<!-- part -->
## judge.txt: what counts as a difference (0 / 33 / 23 words)

**2026-12-13:**

> (This line is new; the 2026-12-13 patch had none.)

**New:**

> • When the owner rejected an example, a fault the owner's words name in it is a difference when the work shows that fault.

<!-- part -->
## The script's own copy of the examples section (59 / 141 / 141 words)

**2026-12-13:**

> One text for both prompts:
>
> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Judge the work itself: a difference counts when the work shows it.

**New:**

> Equals the two sections above (one text for the judges, one for the second session).
