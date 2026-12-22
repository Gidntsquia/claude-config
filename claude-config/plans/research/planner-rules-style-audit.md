# The trial patch's planner rules checked against docs/agent-style.md

Answers: which agent-style rules the human-input trial patch's planner rules, SKILL.md lines and judge prompts break; which tests pin their wording; where the rules can live; draft rewrites.

Researcher's report, 2026-12-14, 12:21–12:23 PM ET. Checked in a scratch copy of `4369d7c` with `plans/human-input-trial.patch` applied. `docs/agent-style.md` has 42 numbered rules.

## A. The added planner text

Patched `agents/planner.md` lines 226 (pilot first), 227 (carrying the verdict), 228 (labelling the references), and one sentence at the end of line 230 (the `Lines` bullet): "Judge mode's `Rejected:` and `Accepted:` lines follow them, one per item." Full text: `plans/research/planner-rules-earlier-practices.md`, heading "A.".

## B. Rule by rule: the planner text

Breaks 9 rules, partly breaks 3, does not meet 1.

- 1 "Say what to do, not what to avoid": PARTLY. "the plan has no `## Judged loop` and the time-limit question is not asked" and ""Unsure" writes no line" say what is left out, not what happens instead.
- 2 "Ordered work is a numbered list, one sentence per step": BREAKS. Carry, label, time limit, write the lines is an order held only in prose over three bullets; the labelling bullet holds 5 sentences.
- 3 "Colleague test": BREAKS. "this result" (which?); "the user's verdict" (EVAL's `Verdict:` is ship | rerun worker | replan, evaluator.md:243); "one AskUserQuestion round … 4 pictures a round"; "judges are calibrated" (no such step; the mechanism is `check` with anchors); whether labelling happens in the pilot plan or the replan is unsaid.
- 4 "Give the reason with the rule": BREAKS on line 228 (no reason for the labelling round, for "Unsure", for "Every picture stays under `References:`").
- 5 "Plain wording": BREAKS on "must fail what the user rejected".
- 8 "One place per rule": PARTLY. "Then the time-limit question is asked and the section written as below" repeats line 229; "Mode `judge`," three times; the pilot rule is about a plan without the section yet sits under the section's bullet.
- 11 "The user leads; each rule holds every time it applies": BREAKS. The pilot rule fires on every judge-mode plan without an EVAL, even when the user already gave rejected examples or turns a pilot down; the labelling round has no condition for no references or references that are not pictures.
- 21 "Instructions concrete enough to verify": BREAKS. "the researcher's one-sentence description" (researcher.md produces none); "verbatim from the EVAL" names no place (the words are under "User said", evaluator.md:231).
- 22 "One line per question, every named thing exists": BREAKS. Same description; "one round" against "4 pictures a round".
- 26 "Fixed values get a stated reason": PARTLY. "4 pictures a round" and `plans/pilot/` have none.
- 32 "One term per concept": BREAKS. "verdict" collides with EVAL's `Verdict:` and doubles "words"; "result", "first attempt", "pilot" for one thing; "item" for a picture or path; "reference picture" against `References:` (any kind of path).
- 36 "Evaluations first": NOT MET. The only test is a string grep (`test/quick/judge-loop-person.bats:193`); no ask is run on the planner's model.
- 42 "Examples in tags": not broken; the file's pattern is `<example>` blocks of question wording (lines 115–117, 190–192) and the labelling question has none.
- Met: 10, 15, 16, 18, 20, 33, 40. Do not apply: 6, 7, 9, 12, 13, 14, 17, 19, 23, 24, 25, 27, 28, 29, 30, 31, 34, 35, 37, 38, 39, 41.

## C. The other definition text in the patch

- `skills/judge-loop/SKILL.md` (patched lines 24–25, 36, 38, 47, 55): rules 1 and 16 break on "Never write, edit or delete those lines or copies" (bare never, no exception, no positive form); rule 32 breaks ("the user's own anchors" at 36, "person anchors" at 47, "owner" in the prompts). Rules 2, 4, 5, 21, 22, 28, 30 met.
- `skills/judge-loop/prompts/judge.txt` (16–19) and `prompts/filter.txt` (18–21), the same three `=== PERSON` lines: rules 3 and 21 break on "Judge the work itself: a difference counts when the work shows it." (does not say what it guards against); rule 4 breaks (no "because"); rule 32 breaks in filter.txt (the filter confirms or rejects claims, it does not "judge" or report "differences"); rule 22 partly in judge.txt ("What counts as a difference", lines 32–35, is tied to the description only).

## D. Tests that read planner.md wording

- `test/quick/agent-prompts.bats`: 5 tests read planner.md. Line 194, "the planner names no agent-style file": `grep -niE 'agent-style|agent definition'` must find nothing in planner.md or researcher.md, so a rewrite may not name the guidelines file. The patched copy passes all 16 tests.
- `test/quick/judge-loop-person.bats:193` (added by the patch) requires the exact strings `plans/pilot/`, `Rejected: plans/pilot | <words>`, `Accepted: plans/pilot | <words>`, `a judged loop follows the eval`, `"This is it"`, `"Not this"`, `"Unsure"`, `Accepted: <path> | This is it`, `Rejected: <path> | Not this`, and `grep -c '^## '` equal to 6 (a new heading fails it).
- `test/quick/judge-loop-docs.bats:86` requires `## Judged loop`, `Mode:`, `Wanted:`, `Capture:`, `Guard:`, `Time limit:`, `References:`, `Metric:`, `Direction:`, `Target:`, `cost per round`, `AskUserQuestion`, and "verbatim" or "own words".
- Nothing enforces `docs/agent-style.md` on agent files (only README.md:84, CHANGELOG.md:232 and the test above name it).

## E. Patch and wiki state

- `git apply --check plans/human-input-trial.patch` exits 0 in the clone (12:21 PM ET); 8 files, 354 insertions, 24 deletions.
- The wiki quotes no line the patch changes or adds; `helper-mcp/check-wiki-quotes` is read-only and gives 30 of 38 at HEAD and on the patched copy (the 8 missing are older drift).

## F. How the text around the patch is written

- Line 222: heading in backticks, a colon, one sentence on what the section switches on. Sub-bullets 223–225 open with their condition and are one or two sentences; 225 ends with "because".
- Line 229: imperative, each number with its basis.
- Line 230: each `Name: value` with its meaning in parentheses and its reason inline.
- `## Rounds` (97–174): a count with its reason first (99); triggers as a lettered list; defaults as "by default, because …, and more when …" (159); question wording in `<example>` tags (115–117).
- Step list (25–30): numbered, one sentence a step, pointing on with "as "<Section>" below describes".

## G. Where the three rules could live

1. As now, sub-bullets under the `## Judged loop` bullet, restructured: the pilot as one condition bullet, the replan as a numbered sub-list (carry, label, time limit, lines). Recommended: answers rules 2 and 8, keeps the 6-heading test and one place.
2. A `##` section of their own: matches "as X below describes", but the 6-heading test must change.
3. Folded into `## Rounds` and the step list: one rule in three places (rule 8).
4. A reference file read only in judge mode: a non-agent `.md` in `~/.claude/agents/` loads as an agent, the path needs resolving, and it saves about 8 lines.

## H. Draft rewrites

Replace patched lines 226–228; line 229 stays.

    - Judge mode starts with a pilot, because the judges are held to what the user has rejected or accepted and before a first result there is none. Until `plans/EVAL.md` quotes the user's words on a pilot of this result, the plan is a pilot plan: one requirement builds a first attempt and writes its files to be judged into `plans/pilot/`, `## Ask` says a judged loop follows the eval, and the section and the time-limit question wait for the replan.
    - On the replan whose `plans/EVAL.md` quotes the user's words on the pilot (its `User said` lines), write the section in this order, because each step uses what the one before it settled:
      1. Add `Rejected: plans/pilot | <words>` when the user rejected the pilot or `Accepted: plans/pilot | <words>` when they accepted it, the words copied from the EVAL, because `check` holds every judge to failing what the user rejected.
      2. When `References:` lists pictures, ask one question per picture, 4 to a round because AskUserQuestion takes at most 4. Each question names the picture by its path and says in one sentence what it shows (a line per picture on the researcher's fact list), with the options "This is it", "Not this" and "Unsure". "This is it" adds `Accepted: <path> | This is it` and "Not this" adds `Rejected: <path> | Not this`. A typed answer, once its reading is confirmed as "Rounds" describes, gives its line the user's words in place of the label. "Unsure" leaves the picture unlabelled, because a guessed label would hold the judges to a choice the user did not make. Every picture keeps its place under `References:`, because the judges compare with it either way.
      3. Ask the time-limit question in the next bullet, then write the lines.

Lines-bullet sentence: "Judge mode's `Rejected:` and `Accepted:` lines follow them, one per path, because the script turns each line into an anchor of its own."

What differs and which rule it answers: "verdict" to "the user's words" and `User said` (32, 21, 3); "must fail" to "`check` holds every judge to failing" (5, 21); "has no … is not asked" to "wait for the replan" (1); "calibrated" to "held to" (32, 3); numbered order, repeat of 229 gone (2, 8); "4 to a round because …" (22, 26); the description becomes a fact-list line (21, 22); "When `References:` lists pictures" (11); reasons for "Unsure" and for staying under `References:` (4); the typed answer tied to the confirm-the-reading rule (22; closes the gap in WORKER_NOTES.md:67); "item" to "path" (32); three "Mode `judge`," prefixes gone (8).

The draft does not yet answer: rule 11's first break (the pilot fires even when the user already has rejected examples or turns it down), rule 36 (no evaluation on the planner's model), and the other session's points on the pinned path `plans/pilot`, the labels that say nothing of what is wrong, and references that are not pictures (`plans/research/planner-rules-earlier-practices.md`, heading "B.").

Other files:

- SKILL.md line 36: "Leave those lines and copies as `check` made them, because they are the user's judgement and the judges are held to it; a change to one comes from the user, through the plan." (1, 16). "the user's anchors (`status` counts them as person anchors)" (32).
- judge.txt, third PERSON line: "Report a difference where the work itself shows it, because the examples explain the description and are not the work being judged." (3, 4, 21)
- filter.txt, third PERSON line: "Confirm a claim where the work itself shows it, because the examples explain the description and are not the work being checked." (4, 32)
