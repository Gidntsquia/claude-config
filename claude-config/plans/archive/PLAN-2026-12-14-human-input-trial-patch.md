# Spec: Trial patch that builds the user's judgements into the judged loop, gathered by the planner

## Ask
"Replan based on plans/EVAL.md". From that file, the user's words: "I think I’ve changed my mind on the need for human input; before I said to skip it, but now I agree with Anthropic when they said there should be a few human judgements built into the LLM judge."

- Purpose: "Option 1; help me figure out how we can add human input in the planner phase since I don't want to touch anything once the worker has it" (Option 1 = "Human input in the loop"). Reading confirmed: "Yes, that reading (Recommended)" (the planner gathers all of it before hand-off; nothing asks the user from the worker's start until the evaluator).
- Where it enters: "See previous". Reading confirmed: "Yes, that reading (Recommended)" (the user's rejections as anchors every judge must fail, and the user's critiques in the judges' prompt; no sign-off before a pass, no spot checks).
- How the planner collects it: "A pilot plan first, Label the references".
- Direction: "Drop the slowpoke or any animal creation in this plan; just make the trial edits to system that we can apply later if I like it". Reading: "Yes, but as a patch file".
- Edits in the trial: "Rejected anchors with my critique (Recommended), Planner: pilot first, carry my verdict (Recommended), Planner: label the references (Recommended)".
- How the user tells it is right: "I’ll test it later". Reading confirmed: "Yes, that reading (Recommended)" (done when the patch exists, applies cleanly to main, and the tests pass with it applied in a scratch copy; no page, no real judge run).
- Order: "Yes, lead with the judge (Recommended)".
- The rerun, its subject and its time limit are withdrawn.

Open: none.

## What to build
"Replan based on plans/EVAL.md", "there should be a few human judgements built into the LLM judge": one patch file, applied later by the user, that lets the judged loop take the user's rejected and accepted examples with their words, all gathered by the planner before hand-off.

## Done when
1. `plans/human-input-trial.patch` exists, `git apply --check` on it exits 0 in this clone, and no file outside `plans/` here has changed (R14–R16).
2. In a scratch worktree with the patch applied, plain `test/run` and `test/run --only judge-loop` both end `PASS <n> tests`, new tests included (R6, R13).
3. There, a stand-in judge that passes a `Rejected:` item makes `check` print `check: missed:` naming it, and the judges' first turn holds the user's words (R1–R5).
4. There, `agents/planner.md` holds the pilot, carry and labelling rules (R7–R12).

## Facts
Research ran before round 1 (the folder has files and an EVAL); tiers repo and external.

- Anthropic: "LLM-as-judge graders should be closely calibrated with human experts"; its harness author calibrated with few-shot examples: `plans/research/human-judgements.md`, heading "A.".
- Ways a person's judgement can enter and their cost: same file, heading "C.".
- The Slowpoke loop never passed; the page showed the unchanged first attempt as "Kept best", all judges failing it: `plans/research/slowpoke-run-review.md`, headings "A." and "B.".
- Score, PASS rule, `anchors()`, `anchor_misses`, `confirm_pass` with line numbers: `plans/research/judge-loop-human-input.md`, headings "B." and "C.".
- A judge's first turn is built by `opening` (lines 515–520); only the two prompt copies are hashed (244–247): same file, heading "D.".
- No anchor comes from a person today and the script cannot reach one: headings "C." and "F.".
- Tests, fixture and stand-in tokens (`MAJORS=`, `SEQ=`): heading "I.".
- Earlier practices used here (calibrate on the owner's rejections; anchors the judges were never shown): heading "K.".
- `~/.claude` links into this clone, so an edit here is live at once (AGENTS.md); HEAD is `eca8478` (read 2026-12-13, 12:10 AM ET).
- Unverified: how `cand` and `round` treat a changed prompt hash today (not read); R5 builds both outcomes.

## Requirements
Parts from: "there should be a few human judgements built into the LLM judge", then "Rejected anchors with my critique, Planner: pilot first, carry my verdict, Planner: label the references"

A. Rejected anchors with the user's critique, in `skills/judge-loop/`: serves done-checks 2 and 3
1. (user, "Rejected anchors with my critique") The `## Judged loop` section takes any number of lines `Rejected: <path> | <words>` and `Accepted: <path> | <words>`; the script reads them from PLAN.md on every command.
2. (user) `check` copies each such path not listed under `References:` into `plans/loop/anchors/` as `wrong-person-<n>` or `ref-person-<n>` (n by line order from 1); the existing anchor rules then apply, at `check` and at every pass re-check.
3. (user, "critiques in the judges' prompt") After the references, a judge's first turn lists every `Rejected:` and `Accepted:` item: its label, its files and the user's words, word for word.
4. (default, research K) When the set being judged is a person anchor, that anchor's own item is left out of the first turn.
5. (default) `checked.json` stores a hash of all `Rejected:` and `Accepted:` lines. If a changed prompt hash makes `cand` and `round` refuse today: a changed line refuses the same way; else: they print `check again: person lines changed` and exit 2.
6. (default) Quick tests, added first and seen to fail, cover R2–R5 with the stand-in judge; a missing path makes `check` print `check: missing: <path>` and exit 2.

B. Planner: pilot first, carry the verdict, in `agents/planner.md`: serves done-check 4
7. (user, "A pilot plan first") When the judge-mode rule holds and no `plans/EVAL.md` carries the user's verdict on this result, the plan has no `## Judged loop`; the time-limit question is not asked.
8. (user) That pilot plan requires one first attempt, its files to be judged written to `plans/pilot/`, and `## Ask` says a judged loop follows the eval.
9. (user, "carry my verdict") On a replan whose EVAL quotes the user's verdict on the pilot, the planner writes `Rejected: plans/pilot | <words>` or `Accepted: plans/pilot | <words>`, words verbatim from the EVAL (assumed: the path is `plans/pilot`).
10. (default) Then the time-limit question is asked and the section written as today.

C. Planner: label the references, in `agents/planner.md`: serves done-check 4
11. (user, "Label the references") Before the time-limit question, one AskUserQuestion round names each reference picture by path with the researcher's one-sentence description; options "This is it", "Not this", "Unsure" (4 pictures a round).
12. (user) "This is it" writes `Accepted: <path> | This is it`, "Not this" writes `Rejected: <path> | Not this`, a typed answer replaces the words; "Unsure" writes no line. Every picture stays under `References:`.

D. Delivery as a patch: serves done-checks 1 and 2
13. (user, "Yes, but as a patch file") All edits are made in a scratch `git worktree` of `eca8478` outside this clone; plain `test/run` and `test/run --only judge-loop` end `PASS` there.
14. (user) `plans/human-input-trial.patch` is that worktree's full diff against `eca8478`, new files included; the worktree is then removed and nothing is committed.
15. (default) WORKER_NOTES.md gives the apply command, the discard step, the base commit and both test result lines.
16. (default) The patch also holds the `skills/judge-loop/SKILL.md` lines for R1–R5, a `CHANGELOG.md` line under `## Unreleased` and an `ARCHITECTURE.md` entry.

also, built after the above: `status` ends `; person anchors: <r> rejected, <a> accepted`; WORKER_NOTES.md says to run `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes` after applying.

## Constraints
- Python 3 stdlib for the script; bats tests tagged `feature:judge-loop`, each quick test under 1.5 s alone.
- No file in this clone outside `plans/` changes; no commit, no push; `wiki/`, `settings.json` and `hooks/usage-guard/` untouched.
- No `judge-loop.py` command and no `claude` session is started outside the tests' stand-in; no pet or picture is drawn.
- No file under `skills/` or `agents/` names the user's projects (`test/quick/installed-text.bats`).
- `agents/planner.md` edits keep its existing headings and add only the rules of groups B and C.

## Acceptance criteria
- [ ] Done 3 / R1–R4: in the scratch worktree, the new quick tests show a passed `Rejected:` item gives `check: missed:` with `wrong-person-1`, the first turn holds the words, and an anchor's own item is absent when it is judged.
- [ ] Done 3 / R5–R6: editing a `Rejected:` line after `check` makes `round` refuse; a missing path prints `check: missing:`.
- [ ] Done 4 / R7–R10: `grep -n "plans/pilot" agents/planner.md` in the patched copy shows the pilot and carry rules.
- [ ] Done 4 / R11–R12: the patched `agents/planner.md` holds the three option labels and both line forms.
- [ ] Done 2 / R13: WORKER_NOTES.md quotes both `PASS <n> tests` lines from the scratch worktree.
- [ ] Done 1 / R14–R16: `git apply --check plans/human-input-trial.patch` exits 0 here; `git status --short` lists nothing new outside `plans/`; `git worktree list` shows no scratch worktree.
