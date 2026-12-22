# Word counts and shorter drafts for the human-judgement trial patch's agent text

Answers: how many words each passage of the trial patch's agent text has (2026-12-13, reworded, shortest draft); which agent-style rules shorten or lengthen text; which strings tests pin; which passages can return to their old wording.

Researcher pass of 2026-12-14, 1:30 PM ET, before round 1. Sources: `plans/before-after.md`, `plans/human-input-trial.patch`, `plans/archive/human-input-trial-2026-12-13.patch`, `docs/agent-style.md`, the patched tests.

## Word counts per passage

Whitespace-split words, without `>`, `•`, step numbers and `<example>` tags. (The second researcher counted those tokens too and got 569 and 1,111.)

| # | passage | 12-13 | New | act / explain (New) | draft |
|---|---|---|---|---|---|
| 1 | Planner: the pilot | 75 | 193 | 130 / 63 | 99 |
| 2 | Planner: carrying the user's words | 62 | 78 | 52 / 26 | 45 |
| 3 | Planner: labelling the references | 72 | 237 | 149 / 88 | 144 |
| 4 | Planner: the form of the lines | 11 | 35 | 17 / 18 | 17 |
| 5 | SKILL.md: the user's anchors | 75 | 104 | 91 / 13 | 73 |
| 6 | SKILL.md: a changed line | 19 | 42 | 26 / 16 | 19 |
| 7 | SKILL.md: what status prints | 21 | 31 | 21 / 10 | 25 |
| 8 | SKILL.md: a judge's first turn | 53 | 74 | 51 / 23 | 53 |
| 9 | judge.txt: the examples section | 54 | 64 | 51 / 13 | 60 |
| 10 | filter.txt: the examples section | 54 | 67 | 54 / 13 | 63 |
| 11 | judge.txt: what counts as a difference | 0 | 33 | 23 / 10 | 23 |
| 12 | the script's copy (repeats 9 and 10) | 59 | 141 | — | about 129 |
| | total 1–11 | 496 | 958 | 665 / 293 | 621 |
| | total 1–12 | 555 | 1099 | | about 750 |

"Act" is what the script or the planner needs in order to act (a line form, a file name, an exit string, a step). "Explain" is a because clause, a restated default, a cross-reference or an example.

## The Judged loop bullet

`agents/planner.md`, from `- ## Judged loop` to `- ## Constraints`: 308 words at HEAD `4369d7c`; 528 with the 2026-12-13 patch; 851 with the current patch; about 613 with the drafts below.

## Rules on length

`docs/agent-style.md` rules that keep text short: 2 ("Ordered work is a numbered list, one sentence per step."), 4 ("One clause saying why is enough."), 8 ("Each rule is stated once, where it applies, so the file stays short enough to be followed."), 20 ("A sentence stays when it tells the model something beyond what it knows or can read in the repo, because each paragraph has to justify its token cost."), 22 ("Two lines that pull apart are settled into one."), 30 (SKILL.md under 500 lines), 41 ("A word or sentence count is written as a default with its reason").

Rules that make text longer: 4 (a reason with every rule), 26 (a reason for every number, limit or path), 10 (a named default with an escape hatch), 1 (positive form; a negative that stays says where it applies and why), 16 (an exception and a scope with every prohibition), 3, 21, 11, 15, 18, 40, 42.

Nothing in the file's 133 lines says which side wins when the two pull apart. The nearest are rule 4's "one clause is enough" and rule 20's token-cost test.

## Pinned strings

`agents/planner.md`, `test/quick/judge-loop-person.bats:219-232` in the current patch: `plans/pilot/`, `User said`, `a judged loop follows the eval`, `"This is it"`, `"Not this"`, `"Unsure"`, `Accepted: <path> | This is it`, `Rejected: <path> | <words>`, `Accepted: <path> | <words>`, `Skip the pilot`, `what is wrong`; exactly 6 `^## ` headings; the bullet holds `    1. `, `    2. `, `    3. `; the bullet holds no `verdict|reference picture|pictures a round`.

`test/quick/judge-loop-docs.bats:88-92`: `## Judged loop`, `Mode:`, `Wanted:`, `Capture:`, `Guard:`, `Time limit:`, `References:`, `Metric:`, `Direction:`, `Target:`, `judge`, `number`, `cost per round`, `AskUserQuestion`, and `verbatim|own words`. `test/quick/agent-prompts.bats:195`: planner.md holds neither `agent-style` nor `agent definition`.

`SKILL.md`, `judge-loop-person.bats:185-191`: `Rejected:`, `Accepted:`, `wrong-person-`, `ref-person-`, `check: missing:`, `the user's anchors`, `person anchors`, `a change to one comes from the user, through the plan`; not `Never write|own anchors`. `judge-loop-docs.bats:71-73`: `plans/loop/anchors/`, `wrong-`, `ref-`, the line and command names.

Prompts, `judge-loop-person.bats:192-198`: a whole line `=== PERSON` in both; `judge.txt` holds `Report a difference where the work itself shows it, because` and `a fault the owner's words name in it is a difference when the work shows that fault`; `filter.txt` holds `Confirm a claim where the work itself shows what the claim says, because`.

Script, `judge-loop-person.bats:199-214`: `PERSON_TEXT` (patched lines 62-68) equals each template's `=== PERSON` section word for word. So a prompt rewording is made in the script's text as well, and the two pinned "because" strings keep a reason clause unless the test changes.

## Script mismatch

The script leaves a judged set's own entry out only when that anchor is not also listed under `References:` (`if p["n"] == own and not p["listed"]`). Both versions of passage 8 state the rule without that condition.

## Drafts

Counts are draft / 2026-12-13 / New. Every draft keeps the pinned strings.

- 1 (99/75/193): "A judge-mode plan is first a pilot plan, because `check` holds the judges to what the user rejected or accepted and nothing is judged yet: one requirement builds a first attempt into `plans/pilot/` by default (outside the script's `plans/loop/`), its `## Ask` says a judged loop follows the eval, and the section waits for the replan." Sub-bullet: "Skip the pilot when the user's answers already name a path they rejected or accepted, or ask to skip it, and write the section at once by steps 2 and 3, with one `Rejected:` or `Accepted:` line per named path carrying their words." Bends rule 10 ("by default" stands in for "name another folder…").
- 2 (45/62/78): "On the replan after the pilot's eval, write the section in these steps:" then "1. Add a `Rejected:` or `Accepted:` line for the pilot folder, as the user's words under `User said` in `plans/EVAL.md` reject or accept it, with those words copied, because every judge reads them." Bends rule 4 (no reason for the order).
- 3 (144/72/237): step 2 opens "When the section lists `References:`, ask about each path under it, 4 questions a round because AskUserQuestion takes at most 4: name the path, say in one sentence what its fact-list line says it shows, and offer the default labels…". Sub-bullets stay for "This is it", "Not this" (one more question on what is wrong, with its reason), "Unsure" (with its reason), the typed answer, and "stays under `References:`, labelled or not". Step 3: "Ask the time-limit question below, then write the lines." Drops the `<example>` and two reasons (bends rule 4).
- 4 (17/11/35): the line form only, no reason (bends rule 4).
- 5 (73/75/104): one paragraph: "the user's anchors", the copies with (rejected)/(accepted), how n is counted, `check: missing:` (exit 2), "Leave the lines and copies as they are, because they are the user's judgement; a change to one comes from the user, through the plan."
- 6 (19/19/42): the 2026-12-13 text unchanged.
- 7 (25/21/31): "…and ends with the user's anchors as `person anchors: …`".
- 8 (53/53/74): the 2026-12-13 sentence order, with the `=== PERSON` text "(which calls the user "the owner")".
- 9, 10 (60/54/64 and 63/54/67): the pinned third lines, reason cut to "because the examples are not the work being judged" (or "…checked").
- 11 (23/0/33): the pinned clause only (bends rule 4).
- 12: follows 9 and 10; `before-after.md` could read "equals the two sections above".

## Which passages can go back

- Unchanged: 6.
- One small edit: 4 (+6, the pinned line form), 7 (+4, rule 32), 8 (about +0), 9 and 10 (+6, +9, third line only), 5 (−2, "Never write…" becomes "Leave…").
- Shorter than before: 2 (45 against 62, as step 1).
- Need more words: 3 (about +72: the "Not this" follow-up, the reason for 4 a round, the reason for "Unsure", the confirmed typed answer, the References condition), 1 (about +24: the skip rule), 11 (+23, new line), 12 (follows 9 and 10).

Researcher's recommendation: the 2026-12-13 wording for 4–10 with those edits, extra words only in 1, 3 and 11, because only those fix rule breaks (2, 4, 11, 21, 22, 26, earlier fault 3) that need new behaviour.

## Patch state

`git apply --check plans/human-input-trial.patch` exits 0; HEAD is `4369d7c` (1:30 PM ET, 2026-12-14).
