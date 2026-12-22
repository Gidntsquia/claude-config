# Spec: Reword the agent text of the human-judgement trial patch to the agent best practices from the research

## Ask
"Replan based on plans/EVAL.md". From that file, the user's words: "This doesn’t seem to be written with all the agent definition guidlines listened to. Send back to the planner".

- Purpose, typed: "Review the original purpose of this plan. I want to improve the worker/judge loop. The worker did it, but it didn't make the adjustments in line with the agent best practices from our research". Reading confirmed: "Yes, that reading (Recommended)" (the purpose stays the user's judgements built into the judged loop; what the worker built stands; every piece of agent text it added is redone to the best practices; the plan leads with the loop, not the planner).
- Scope: "All text + earlier practices".
- How the user tells it is right: "Rule-by-rule table (Recommended), I read them on my phone, Tests still pass". Trial asks on the planner: "Leave them out" (replaces the round-1 pick of them).
- Pilot rule: "Pilot by default, can skip (Recommended)".
- Labelling: "Labels + your reason (Recommended)".
- Carried from the plan of 2026-12-13, still holding: "Yes, but as a patch file"; "I’ll test it later"; "A pilot plan first, Label the references"; the user's rejections as anchors every judge must fail and the user's critiques in the judges' prompt.
- The user dismissed the menu on delivery; planner's default: the patch file is rebuilt whole and the 2026-12-13 version kept in `plans/archive/` (assumed).

Open: none.

## What to build
"Replan based on plans/EVAL.md", "This doesn’t seem to be written with all the agent definition guidlines listened to. Send back to the planner": the trial patch that builds the user's judgements into the worker/judge loop keeps its script and behaviour, and all agent text it adds is rewritten "in line with the agent best practices from our research".

## Done when
1. The user reads `plans/before-after.md`, old text over new for every rewritten passage, and finds the new text written to the guidelines (R1–R12, R14).
2. `plans/style-table.md` shows each of the 42 guideline rules and the 11 earlier faults as met with a quoted phrase, or not applying with a reason, for all three text sets; rule 36 alone reads as left out by the user (R13).
3. In a scratch worktree with the new patch applied, plain `test/run` and `test/run --only judge-loop` end `PASS <n> tests` (R15–R16).
4. `git apply --check plans/human-input-trial.patch` exits 0 here and no file outside `plans/` has changed (R17–R18).

## Facts
Research ran before round 1 (the folder has files and an EVAL), with one later pass after round 1 on trial asks; tier repo.

- The guidelines are `docs/agent-style.md`, 42 numbered rules; the planner text breaks 9, partly breaks 3: `plans/research/planner-rules-style-audit.md`, heading "B.".
- The patch's `SKILL.md` lines and the `=== PERSON` lines of `prompts/judge.txt` and `prompts/filter.txt` break rules 1, 3, 4, 16, 21, 22, 32: same file, heading "C.".
- Draft rewrites for every passage, with the rule each change answers and what the drafts leave unanswered: same file, heading "H.".
- Eleven faults from earlier research (one kind pinned, fixed path, scripted labels, bullets of 60–80 words): `plans/research/planner-rules-earlier-practices.md`, heading "B.".
- Which values `judge-loop.py` reads and must stay literal, and which are the planner's defaults: same file, heading "C.".
- Tests that pin planner wording, including "6 `## ` headings" and "names no agent-style file": `plans/research/planner-rules-style-audit.md`, heading "D.".
- The patch applies to `4369d7c`; the wiki quotes none of its lines: same file, heading "E.".
- The old text, word for word: `plans/research/planner-rules-earlier-practices.md`, heading "A."; what the patch does: `plans/WORKER_NOTES.md`.
- Trial asks are left out; how they could run later: `plans/research/planner-trial-asks.md`, heading "E.".

## Requirements
Parts from: "I want to improve the worker/judge loop. The worker did it, but it didn't make the adjustments in line with the agent best practices from our research"

A. The loop's own text, `skills/judge-loop/`: serves done-checks 1 and 2
1. (user, "All text + earlier practices") `SKILL.md`'s "Never write, edit or delete those lines or copies" becomes a positive sentence with its reason and its exception: a change comes from the user, through the plan (research H).
2. (default) `SKILL.md` says "the user's anchors" throughout and states once that `status` prints them as "person anchors" and the judges' text says "the owner"; script output is unchanged.
3. (user) The third `=== PERSON` line of `judge.txt` tells the judge to report a difference where the work itself shows it, with a "because" clause saying the examples explain the description and are not the work judged.
4. (user) The same line of `filter.txt` speaks of confirming a claim, in the filter's own terms, with its "because" clause.
5. (default) `judge.txt`'s "What counts as a difference" gains one sentence: a fault the owner's words name in a rejected example counts when the work shows that fault.
6. (default) The script's built-in copy of the `=== PERSON` text equals the two templates word for word.

B. The planner's rules, `agents/planner.md`: serves done-checks 1 and 2
7. (default, research G) The rules stay under the `## Judged loop` bullet: one pilot bullet, then a numbered sub-list for the replan (carry, label, time limit then lines), one action per step; no new `## ` heading.
8. (user, "Pilot by default, can skip") A judge-mode plan is a pilot plan until the EVAL's `User said` lines hold the user's words on the pilot; the section and time-limit question come with the replan. Stated positively, with its reason.
9. (user) The pilot is skipped when the user's answers name a path they rejected or accepted, or say to skip; the section is then written at once, one line per named path with the user's words.
10. (user) Carry step: `Rejected:` when the user's words reject the pilot, `Accepted:` when they accept it, words copied from `User said`; `plans/pilot/` is named once as the default folder with its reason.
11. (user, "Labels + your reason") Label step: for every path under `References:`, of any kind, one question naming the path and what it shows (from a fact-list line), options "This is it", "Not this", "Unsure"; 4 a round, with the AskUserQuestion reason.
12. (user) "Not this" is followed by one question on what is wrong, offering likely faults; that answer becomes the `Rejected:` line's words. "This is it" writes `Accepted: <path> | This is it`. "Unsure" leaves the reference unlabelled, with its reason.
13. (default) A typed answer gives its line the user's words once its reading is confirmed as "Rounds" describes; the line form is defined once, in the `Lines` bullet.
14. (user, "earlier practices") Across groups A and B: one term per thing ("the user's words", "pilot", "reference", "path"); every rule carries its reason; every fixed value is a default with its reason; no sentence or bullet over 80 words.

C. Proof the user reads: serves done-checks 1 and 2
15. (user, "Rule-by-rule table") `plans/style-table.md`: one row per guideline rule 1–42 and per earlier fault 1–11, one column each for planner, `SKILL.md` and prompts; a cell quotes the phrase that meets it or reads "does not apply: <reason>". Rule 36 reads "left out by the user".
16. (user, "I read them on my phone") `plans/before-after.md`: one heading per rewritten passage, the 2026-12-13 text then the new text, nothing else.

D. Tests and delivery: serves done-checks 3 and 4
17. (user, "Tests still pass") `test/quick/judge-loop-person.bats`'s wording test is changed first to the new strings (`User said`, the three labels, `plans/pilot/`, `a judged loop follows the eval`, 6 headings), seen to fail, then passes; every behaviour test stays.
18. (default, assumed) Work happens in a scratch `git worktree` of `4369d7c` outside this clone with the old patch applied; the old patch is copied to `plans/archive/human-input-trial-2026-12-13.patch`; `plans/human-input-trial.patch` becomes the worktree's full diff; the worktree is removed.

also, built after the above: one `<example>` of a labelling question in the planner, in the file's own tag style; the patch's `CHANGELOG.md` line names the rewording; `WORKER_NOTES.md` gives the apply and discard commands, the base commit and both test result lines.

## Constraints
- Stack as the repo has it: Python 3 stdlib script, bats tests tagged `feature:judge-loop`, each quick test under 1.5 s alone.
- The script's behaviour, its line forms (`Rejected: <path> | <words>`, `Accepted: <path> | <words>`), its output strings and anchor names stay as built; only R6's text and the prompts change.
- `agents/planner.md` and `agents/researcher.md` hold neither "agent-style" nor "agent definition" (`test/quick/agent-prompts.bats:194`); `test/quick/judge-loop-docs.bats:86`'s strings stay.
- No file in this clone outside `plans/` changes; no commit, no push; `wiki/`, `settings.json` and `hooks/usage-guard/` untouched.
- No `claude` session and no `judge-loop.py` command runs outside the tests' stand-in.
- No file under `skills/` or `agents/` names the user's projects.

## Acceptance criteria
- [ ] Done 1 / R1–R6: `plans/before-after.md` shows the old and new `SKILL.md` sentence and both `=== PERSON` lines; `grep -n "Never write" ` finds nothing in the patched `SKILL.md`; the script's text and the templates match by `diff`.
- [ ] Done 1 / R7–R13: in the patched `agents/planner.md` the `## Judged loop` bullet holds one pilot bullet and steps `1.`–`3.`; `grep -c '^## '` is 6; `grep -n "verdict"` finds nothing inside that bullet; the skip rule and the "what is wrong" question are there.
- [ ] Done 2 / R14–R15: `plans/style-table.md` has 53 rows and no empty cell; only rule 36 reads "left out by the user"; a word count of each added sentence and bullet is at most 80.
- [ ] Done 1 / R16: the evaluator shows `plans/before-after.md` to the user as phone pictures and asks whether the new text follows the guidelines.
- [ ] Done 3 / R17: `WORKER_NOTES.md` quotes the failing run of the changed wording test and both `PASS <n> tests` lines from the scratch worktree.
- [ ] Done 4 / R18: `git apply --check plans/human-input-trial.patch` exits 0; `git status --short` lists nothing new outside `plans/`; `git worktree list` shows only this clone; the archived patch exists.
