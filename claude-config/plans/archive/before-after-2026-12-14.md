# Before and after: the agent text of the human-judgement trial patch

<!-- part -->
## Planner: the pilot

**2026-12-13:**

> • Mode `judge`, pilot first: when no `plans/EVAL.md` carries the user's verdict on this result, the plan has no `## Judged loop` and the time-limit question is not asked, because judges are calibrated on what the user has rejected or accepted, and before a first result there is none. That pilot plan requires one first attempt, with its files to be judged written to `plans/pilot/`, and its `## Ask` says a judged loop follows the eval.

**New:**

> • A judge-mode plan is a pilot plan until `plans/EVAL.md` holds the user's words on a pilot under `User said`, because `check` holds the judges to what the user has rejected or accepted, and before a first attempt nothing of this result has been either.
>
>     • A pilot plan has one requirement that builds a first attempt and writes its files to be judged into the pilot folder, and its `## Ask` says a judged loop follows the eval; the section and the time-limit question come with the replan.
>
>     • The pilot folder is `plans/pilot/` by default, because it lies outside `plans/loop/`, which the loop's script owns, and both the EVAL and a `Rejected:` line can name it; name another folder when the project already keeps its attempts in one.
>
>     • Skip the pilot when the user's answers name a path they rejected or accepted, or say to skip it, because the judges then have the user's words already or the user chose a loop without them.
>
>     • After a skip, write the section at once by steps 2 and 3 below, with one `Rejected:` or `Accepted:` line per named path that carries the user's words about it.

<!-- part -->
## Planner: carrying the user's words on the pilot

**2026-12-13:**

> • Mode `judge`, carrying the verdict: on a replan whose EVAL quotes the user's verdict on the pilot, the section gets the line `Rejected: plans/pilot | <words>` or `Accepted: plans/pilot | <words>`, the words verbatim from the EVAL, because every judge is given them and must fail what the user rejected. Then the time-limit question is asked and the section written as below.

**New:**

> • On the replan that follows the pilot's eval, write the section in these steps, because each uses what the one before it settled:
>
>     ⁠1. Carry the user's words on the pilot: add a `Rejected:` line for the pilot folder when the words under `User said` reject the pilot, or an `Accepted:` line when they accept it, with the words copied from there, because every judge reads them and `check` passes only when each judge fails what the user rejected.

<!-- part -->
## Planner: labelling the references

**2026-12-13:**

> • Mode `judge`, labelling the references: before the time-limit question, one AskUserQuestion round names each reference picture by its path with the researcher's one-sentence description, 4 pictures a round, with the options "This is it", "Not this" and "Unsure". "This is it" writes `Accepted: <path> | This is it`, "Not this" writes `Rejected: <path> | Not this`, a typed answer replaces the words, and "Unsure" writes no line. Every picture stays under `References:`.

**New:**

> ⁠2. Label each reference: when the section will list `References:`, ask one question for every path under it, whatever kind of file it is, because a reference the user has judged tells the judges whether to steer toward it or away from it.
>
>     • The question names the path and says in one sentence what it shows, taken from a line of the fact list, with the options "This is it", "Not this" and "Unsure"; these three labels are defaults, reworded when the reference calls for other words.
>
>     • Ask 4 of these questions a round, because AskUserQuestion takes at most 4 in one call.
>
>     • "This is it" adds `Accepted: <path> | This is it`.
>
>     • "Not this" is followed by one question on what is wrong with that reference, offering its likely faults as options, and the answer becomes the words of its `Rejected:` line, because "Not this" alone gives a judge nothing to look for.
>
>     • "Unsure" leaves the reference unlabelled, because a guessed label would hold the judges to a choice the user did not make.
>
>     • A typed answer gives its line the user's words once its reading is confirmed as "Rounds" describes.
>
>     • Every path keeps its place under `References:`, because the judges compare the result with it either way.
>
>     <example>
>
>     `<path>` shows <what its fact-list line says it shows>. Is this what the result should be like?
>
>     </example>
>
> ⁠3. Ask the time-limit question the next bullet describes, then write the lines.

<!-- part -->
## Planner: the form of the lines

**2026-12-13:**

> Judge mode's `Rejected:` and `Accepted:` lines follow them, one per item.

**New:**

> • Judge mode's `Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines follow them, one per path, because the script turns each line into an anchor of its own and gives every judge its words.

<!-- part -->
## SKILL.md: the user's anchors

**2026-12-13:**

> The plan's `Rejected:` and `Accepted:` lines are the user's own anchors, and `check` makes them: it copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), n being the line's place among those lines. Never write, edit or delete those lines or copies, because they are the user's judgement and the judges are held to it. A path that is not there ends `check` with `check: missing: <path>` (exit 2).

**New:**

> The plan's `Rejected:` and `Accepted:` lines are the user's anchors, and `check` makes them:
>
> • It copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), where n counts every `Rejected:` and `Accepted:` line from 1 in the plan's order.
>
> • Leave those lines as the plan has them and the copies as `check` made them, because they are the user's judgement and the judges are held to it; a change to one comes from the user, through the plan, and the next `check` copies it again.
>
> • A path that is not there ends `check` with `check: missing: <path>` (exit 2).

<!-- part -->
## SKILL.md: a changed line

**2026-12-13:**

> The `Rejected:` and `Accepted:` lines are frozen with them, and a changed line stops the loop the same way.

**New:**

> • Judge mode with the user's anchors: the `Rejected:` and `Accepted:` lines are frozen with the prompts, and a changed line stops the loop the same way, because judges checked against one set of the user's words have not been checked against another.

<!-- part -->
## SKILL.md: what status prints

**2026-12-13:**

> `judge-loop.py status` prints the round, the kept best and the time used, and ends with `person anchors: <r> rejected, <a> accepted`.

**New:**

> `judge-loop.py status` prints the round, the kept best and the time used, and ends with the count of the user's anchors, which it prints as `person anchors: <r> rejected, <a> accepted`.

<!-- part -->
## SKILL.md: what a judge's first turn lists

**2026-12-13:**

> • After the references, a judge's first turn lists every `Rejected:` and `Accepted:` item with its label, its files and the user's words, word for word (the `=== PERSON` section of each prompt is the text above them). When the set being judged is one of those anchors, its own item is left out.

**New:**

> • After the references, a judge's first turn lists every `Rejected:` and `Accepted:` path with its label, its files and the user's words, word for word, under the `=== PERSON` section of the prompt, which calls the user "the owner".
>
> • When the set being judged is one of the user's anchors, that anchor's own entry is left out, because a judge told the user's judgement of the set in front of it only repeats it.

<!-- part -->
## judge.txt: the examples section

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
## filter.txt: the examples section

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
## judge.txt: what counts as a difference

**2026-12-13:**

> (This line is new; the 2026-12-13 patch had none.)

**New:**

> • When the owner rejected an example, a fault the owner's words name in it is a difference when the work shows that fault, because the owner has already said it is not wanted.

<!-- part -->
## The script's own copy of the examples section

**2026-12-13:**

> One text for both prompts:
>
> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Judge the work itself: a difference counts when the work shows it.

**New:**

> For the judges:
>
> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Report a difference where the work itself shows it, because the examples explain the description and are not the work being judged.
>
> For the second session, which confirms claims:
>
> The owner has looked at the examples below and judged each one; the owner's own words about it are given with it.
>
> An example the owner rejected shows what is not wanted, and an example the owner accepted shows what is wanted.
>
> Confirm a claim where the work itself shows what the claim says, because the examples explain the description and are not the work being checked.
