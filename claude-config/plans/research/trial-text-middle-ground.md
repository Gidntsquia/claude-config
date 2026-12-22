# A middle-ground wording for the trial patch's agent text

Answers: which reasons in the trial patch's reworded agent text change what the reader does; the middle-ground text per passage between the short draft and the rewording; the rule that decides whether a clause stays.

Researcher pass of 2026-12-14, 1:44 PM ET, after round 2, on the user's answer "No hard cap. Do more research to find a good middle ground".

## Clause classes

Class (i) prevents a wrong act; (ii) lets the reader tune a default or handle a case the rule does not name; (iii) restates what the reader knows or can read from the rule, the tool or the repo. Passages 1–11 hold 17 "because" clauses (the other 2 of the 19 are in passage 12).

- P1: R1 "because `check` holds the judges to what the user has rejected or accepted, and before a first attempt nothing of this result has been either" (25) (i). R2 the pilot-folder reason (21) (ii), its half "both … can name it" (iii). Escape hatch "name another folder when…" (12) (ii). R3 the skip reason (17) (iii).
- P2: R4 "because each uses what the one before it settled" (9) (iii). R5 "because every judge reads them" (5) (i). R6 "and `check` passes only when…" (12) (iii).
- P3: R7 steer toward/away (19) (iii). "whatever kind of file it is" (6) (iii). "these three labels are defaults, reworded…" (13) (ii). R8 "because AskUserQuestion takes at most 4 in one call" (9) (iii), kept short for rule 26. R9 "'Not this' alone gives a judge nothing to look for" (11) (i). R10 "a guessed label would hold the judges to a choice the user did not make" (16) (ii). R11 "the judges compare the result with it either way" (10) (i). `<example>` body (17) (iii).
- P4: R12 the script reason (18) (iii).
- P5: R13 "because they are the user's judgement and the judges are held to it" (13) (i), second half (iii). "and the next `check` copies it again" (7) (iii).
- P6: R14 (16) and the label "Judge mode with the user's anchors:" (6) (iii).
- P7: "the count of the user's anchors, which it prints as" (10) (iii).
- P8: "which calls the user 'the owner'" (6) (ii). R15 "only repeats it" (17) (iii).
- P9, P10: R16, R17 "because the examples explain the description and are not the work being judged/checked" (13 each) (i), "explain the description" (ii).
- P11: R18 "because the owner has already said it is not wanted" (10) (ii).

Totals: (i) 5 clauses, (ii) 6, (iii) 14 clauses and parts.

## What else made the rewording longer

Sub-bullets that each restate a subject (P1 about 13 words, P3 the largest share, P5, P8), restated defaults, the "Rounds" cross-reference (8, behaviour), the `<example>` (17), and mean sentence length 26.8 words against 22.2. New behaviour accounts for: P1 skip rule 49, P3 about 35, P11 23.

## Pinned strings and the middle ground

No test pins R2, the escape hatch, the labels-default clause, R10, R18 or the "owner" clause. P9 and P10 are pinned only up to "…, because". `PERSON_TEXT` in `judge-loop.py` equals each template's `=== PERSON` section, so P9/P10 unchanged from the current patch means no script or prompt edit. "verdict" cannot return to passages 1–4.

## Cut line

Running total for passages 1–11 from the 621-word short draft, most useful first: full P9/P10 reason 629; R11 642; pilot-folder default with reason and escape hatch 663; labels as defaults 670; R18 680; P8 condition and "owner" clause 693; long merged sentences in P1 and P3 split again 724 (the recommended line). Below it: R7 743; R3 760; R14 and its label 782; R4, R6, R12, R15 838; the rest about 878; the sub-bullet form 958.

At 724 words: 11 of 29 sentences carry "because" (38 %, the top of planner.md's 29–38 %); mean sentence 25.0 words. With passage 12 (141 words, as in the current patch) the total is 865.

## Middle-ground text

Counts: 2026-12-13 / short / reworded / middle. Pinned strings and banned words checked by script.

P1 (75 / 99 / 193 / 138):

    - A judge-mode plan is a pilot plan until `plans/EVAL.md` holds the user's words on a pilot under `User said`, because `check` holds the judges to what the user rejected or accepted and nothing of this result is judged yet. Its one requirement builds a first attempt into the pilot folder, and its `## Ask` says a judged loop follows the eval; the section and the time-limit question wait for the replan.
        - The pilot folder is `plans/pilot/` by default, because the loop's script owns `plans/loop/`; name another folder when the project already keeps its attempts in one.
        - Skip the pilot when the user's answers name a path they rejected or accepted, or say to skip it, and write the section at once by steps 2 and 3, one `Rejected:` or `Accepted:` line per named path with the user's words.

P2 (62 / 45 / 78 / 46):

    - On the replan that follows the pilot's eval, write the section in these steps:
        1. Add a `Rejected:` or `Accepted:` line for the pilot folder, as the words under `User said` in `plans/EVAL.md` reject or accept the pilot, with those words copied, because every judge reads them.

P3 (72 / 144 / 237 / 171):

        2. When the section will list `References:`, ask one question for each path under it, 4 a round because AskUserQuestion takes at most 4.
           - A question names the path, says in one sentence what its fact-list line says it shows, and offers "This is it", "Not this" and "Unsure", default labels reworded when a reference calls for other words.
           - "This is it" adds `Accepted: <path> | This is it`.
           - "Not this" is followed by one question on what is wrong with that reference, with its likely faults as options, and the answer becomes the words of its `Rejected:` line, because "Not this" alone gives a judge nothing to look for.
           - "Unsure" adds no line, because a guessed label holds the judges to a choice the user did not make.
           - A typed answer gives its line the user's words once its reading is confirmed as "Rounds" describes.
           - Every path stays under `References:`, labelled or not, because the judges compare the result with it either way.
        3. Ask the time-limit question below, then write the lines.

P4 (11 / 17 / 35 / 17):

    - Judge mode's `Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines follow them, one per path.

P5 (75 / 73 / 104 / 78):

    The plan's `Rejected:` and `Accepted:` lines are the user's anchors, and `check` makes them: it copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), n being the line's place among those lines. Leave the lines and the copies as they are, because they are the user's judgement; a change to one comes from the user, through the plan. A path that is not there ends `check` with `check: missing: <path>` (exit 2).

P6 (19 / 19 / 42 / 19):

    The `Rejected:` and `Accepted:` lines are frozen with them, and a changed line stops the loop the same way.

P7 (21 / 25 / 31 / 25):

    `judge-loop.py status` prints the round, the kept best and the time used, and ends with the user's anchors as `person anchors: <r> rejected, <a> accepted`.

P8 (53 / 53 / 74 / 66):

    - After the references, a judge's first turn lists every `Rejected:` and `Accepted:` path with its label, its files and the user's words, word for word (the `=== PERSON` section of each prompt, which calls the user "the owner", is the text above them). When the set being judged is one of those anchors and is not also listed under `References:`, its own entry is left out.

P9 (54 / 60 / 64 / 64), P10 (54 / 63 / 67 / 67), P11 (0 / 23 / 33 / 33): the current patch's text, unchanged (`plans/before-after.md`, "New"). P12: the current patch's script text, unchanged (141).

Totals, passages 1–11: 496 / 621 / 958 / 724.

## Lean text

The user's round-4 choice, "Leaner, about 660" (written by the planner from the text above, 2026-12-14). It is the middle-ground text with four clauses taken out; everything else stands word for word. Counted with the sentences split as above it is about 690 words for passages 1–11; no ceiling applies.

1. P3, step 2 reads: "When the section will list `References:`, ask one question for each path under it." (", 4 a round because AskUserQuestion takes at most 4" is out: the tool's own definition gives the limit.)
2. P3, first sub-bullet reads: "A question names the path, says in one sentence what its fact-list line says it shows, and offers "This is it", "Not this" and "Unsure"." (", default labels reworded when a reference calls for other words" is out.)
3. P8's bracket reads: "(the `=== PERSON` section of each prompt is the text above them)". (", which calls the user "the owner"," is out.) The condition "and is not also listed under `References:`" stays: it is what the script does.
4. P11 reads: "When the owner rejected an example, a fault the owner's words name in it is a difference when the work shows that fault." (", because the owner has already said it is not wanted" is out.)

P1, P2, P4, P5, P6, P7: the middle-ground text. P9, P10, P12: the current patch's text, so `PERSON_TEXT` in the script does not change.

Reasons that remain (8 clauses): P1 "because `check` holds the judges…", P1 "because the loop's script owns `plans/loop/`", P2 "because every judge reads them", P3 "because "Not this" alone gives a judge nothing to look for", P3 "because a guessed label holds the judges to a choice the user did not make", P3 "because the judges compare the result with it either way", P5 "because they are the user's judgement", P9/P10 "because the examples explain the description and are not the work being judged/checked".

## Rule 4 as committed

In `docs/agent-style.md`, rule 4 keeps its number and its source lines; its title and its sentences become:

Title: "Give the reason where it is new."

Text: "A clause saying why stays when a reader without it would act differently: do the wrong thing in a case the rule covers, or lack a basis for a case the rule does not name. A clause the reader could rebuild from the rule, the tool's own limits or the repo goes, and a reason that stays is one clause, because each paragraph has to justify its token cost (rule 20)."

Rule 26: "in a script or prompt" becomes "in a script (a comment), or in a prompt where rule 4 calls for one".

## The rule for a clause

"A clause stays when a reader without it would act differently: do the wrong thing in a case the rule covers, or lack a basis for a case or a departure the rule does not name. A clause the reader could rebuild from the rule, the tool's own limits or the repo goes, and a reason that stays is one clause."

Applied: P3 keeps R9, R10, R11 and the labels-default clause, and loses R7, "whatever kind" and the `<example>`; P6 returns to its 2026-12-13 text; P11 keeps R18. The researcher recommends putting this rule into the amended rule 4.
