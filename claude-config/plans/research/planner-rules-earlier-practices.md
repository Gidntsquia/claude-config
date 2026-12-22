# Earlier agent-definition practices and the trial patch's three planner rules

Answers: which earlier agent-definition practices and faults apply to the human-input trial patch's planner rules (pilot, carried verdict, labelled references); which values judge-loop.py reads and which are the planner's choices.

Researcher's report, 2026-12-14, 12:21 PM ET. Sources: `plans/human-input-trial.patch` (L34–36, L116–414, L456, L613–620), `docs/agent-style.md` (42 rules), `agents/evaluator.md` L231, and seven research files in other projects (named under C).

## A. The text the patch adds to agents/planner.md

Three bullets under the `## Judged loop` part (patch lines 34–36):

(a) "Mode `judge`, pilot first: when no `plans/EVAL.md` carries the user's verdict on this result, the plan has no `## Judged loop` and the time-limit question is not asked, because judges are calibrated on what the user has rejected or accepted, and before a first result there is none. That pilot plan requires one first attempt, with its files to be judged written to `plans/pilot/`, and its `## Ask` says a judged loop follows the eval."

(b) "Mode `judge`, carrying the verdict: on a replan whose EVAL quotes the user's verdict on the pilot, the section gets the line `Rejected: plans/pilot | <words>` or `Accepted: plans/pilot | <words>`, the words verbatim from the EVAL, because every judge is given them and must fail what the user rejected. Then the time-limit question is asked and the section written as below."

(c) "Mode `judge`, labelling the references: before the time-limit question, one AskUserQuestion round names each reference picture by its path with the researcher's one-sentence description, 4 pictures a round, with the options "This is it", "Not this" and "Unsure". "This is it" writes `Accepted: <path> | This is it`, "Not this" writes `Rejected: <path> | Not this`, a typed answer replaces the words, and "Unsure" writes no line. Every picture stays under `References:`."

Sentence added to the `Lines` bullet: "Judge mode's `Rejected:` and `Accepted:` lines follow them, one per item."

The patch's test `test/quick/judge-loop-person.bats` (patch L613–620) checks with `grep -F` that planner.md holds: `plans/pilot/`, both `plans/pilot | <words>` lines, `a judged loop follows the eval`, `"This is it"`, `"Not this"`, `"Unsure"`, `Accepted: <path> | This is it`, `Rejected: <path> | Not this`. A rewrite of the rules has to change this test too.

## B. Which earlier practices and faults apply to the three rules

1. Pins one kind of thing. (c) says "reference picture" and "4 pictures a round", but judge mode judges any files; the patch's own test labels `ref.txt` (L456). Asked for instead: the method for any reference item, pictures as one case.
2. Fixed path without a reason: `plans/pilot/` (rule 26). Asked for: a default folder with its reason (outside `plans/loop/`; both the EVAL and the `Rejected:` line can name it).
3. Scripted strings: "This is it", "Not this", "Unsure" become the user's words every judge reads, yet say nothing about what is wrong; "a typed answer replaces the words" is a partial way out (rule 10). Asked for: named defaults, and the user's own reason as the words.
4. Fixed number, unclear reason, and a contradiction: "4 pictures a round" has no reason (the real one: AskUserQuestion takes at most 4 questions a call; rule 41 allows a cap with its reason). "one AskUserQuestion round" contradicts it with more than 4 references (rule 22).
5. Things that may not exist (rule 22): "the researcher's one-sentence description" is not in the researcher's reply format; "whose EVAL quotes the user's verdict on the pilot" does not say where (evaluator.md L231 puts the words under "User said").
6. Negatives: (a) is defined by absence ("has no `## Judged loop` and the time-limit question is not asked"); "Unsure writes no line". Positive form: "the first plan is a pilot: one attempt into <folder>; the loop and its time-limit question come with the replan".
7. Ordered work written as bullets: pilot, eval, replan carrying the verdict, labelling, time-limit question is a sequence (rule 2 wants a numbered list); "before/then the time-limit question" is said in all three bullets (rule 8).
8. Missing reason and a repeated rule: (c) has no reason clause (rule 4); the line form is stated three times (rule 8).
9. Wall of text: each bullet is 60–80 words in one sentence group.
10. (b) pins one path inside the contract form: should read `Rejected: <pilot folder> | <the user's words>`.
11. The file grows instead of being rewritten: earlier advice was to rewrite the existing line, not add beside it.

Recommended: rewrite the three bullets as one numbered sequence for judge mode, the line form stated once in `Lines`, each fixed value a default with its reason; that clears rules 2, 4, 8, 10, 22, 26 and 41 and the one-kind pin in one rewrite.

## C. Contracts a program reads, and the planner's own choices

Contracts (read by `read_section` in the patched `skills/judge-loop/scripts/judge-loop.py`; must stay literal):

- Line names `Rejected:` and `Accepted:` (an optional bullet, bold or backticks is accepted).
- Form `<path> | <words>`: a `|`, a non-empty path, non-empty words; else refused.
- The path is relative to the project root or absolute and must exist at `check` (`check: missing:`, exit 2). A path also under `References:` stays a reference; any other is copied to `wrong-person-<n>` or `ref-person-<n>`.
- The lines count only in `Mode: judge`; they are hashed, and a changed line stops `cand` and `round` until `check` then `baseline` run again.
- The words are free text, given verbatim to every judge.
- Older contracts: the `## Judged loop` heading, `References:`, `Mode:`.

The planner's own choices (defaults, to be given with reasons):

- The folder `plans/pilot/` (the script gives it no meaning).
- The labels "This is it", "Not this", "Unsure" and the words written for them.
- "4 pictures a round" (a tool cap; may stay fixed with its reason).
- "one round", the order of the questions, "the researcher's one-sentence description".
- "Every picture stays under `References:`" (a choice whose effect the script decides: a listed path is kept as a reference and not copied as an anchor).

## D. Practices in earlier research that docs/agent-style.md does not hold

`docs/agent-style.md` now has 42 rules; rules 21–42 are the Anthropic items of rag-investigation `agent-definition-practices.md`. Still outside the guide:

- rag-investigation `agent-definition-practices.md`, "other publishers": bundled files by a path relative to the skill root; flags and exit codes in `--help`; point to the source, do not copy it; leave checks to deterministic tools; say when to load each reference file; a Gotchas section; teach a method, not one answer; say when and why to use each tool; show one real example.
- assistant-agent `A-anthropic-docs.md`, "RULES" 2, 10, 11, 12, 15, 16, 17, 18, 20, 21, 25, 27, 28, and "Smaller points".
- worker-building `agent-definition-practices.md`: "the work is yours"; fix a disliked habit by rewriting or removing the line that prescribes it; rewrite the sentence so the file does not grow.
- rag-investigation `prompt-refinement.md`: split paragraphs and sentences over 80 words into lists.
- run-agent-skill-improver `start-wording.md`: leave out a reason clause the model already knows.

## E. Faults an earlier planner.md patch was sent back for

From rag-investigation `patch-audit.md`, `generalize-recall.md`, `prompt-refinement.md`: hardcoded literals; a step holding four sentences; phrases a colleague would stumble on; a rule with no reason; one statement repeated in 2–3 places; text that shows output the reader already sees; bare "never"; a line that pins one file for one situation; 29 negative phrases; paragraphs over 80 words; 14 fixed numbers without reasons; scripted strings nothing reads.
