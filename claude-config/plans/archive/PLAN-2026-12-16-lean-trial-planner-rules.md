# Spec: Make the trial patch's planner rules and other agent text lean, to what the research found, and reword guideline rule 4 to match

## Ask
"Replan based on plans/EVAL.md". From that file, the user's words: "It’s way too wordy. I don’t like it"; who fixes it: "Planner rethinks it".

- What was too wordy: "Both text and file (Recommended)".
- How short, typed: "Justify an approach with research and get back to me"; then "No hard cap. Do more research to find a good middle ground"; then "I want you to back your answer up with online research"; last answer: "Leaner, about 660".
- Guidelines against short text, typed: "Research the best resolution for this"; reading confirmed: "Yes, both parts (Recommended)" (rule 4 reworded to a reason where it is new; the 53-row table replaced by a one-screen list).
- Where the rule 4 change goes: "Worker edits and commits it".
- How the user tells it is right: "Full old over new"; repeats: "One line each, plus counts".
- Plan order, typed: "The most important thing is to make the planner agent definition align with our research. The leaner text is related to that"; reading confirmed: "Yes, the patch's planner rules (Recommended)".
- Judged loop: "No loop (Recommended)".
- Carried from the plans of 2026-12-13 and 2026-12-14, still holding: the trial stays a patch file ("Yes, but as a patch file"); "I’ll test it later"; trial asks on the planner: "Leave them out"; "Pilot by default, can skip (Recommended)"; "Labels + your reason (Recommended)".

Open: the lean text counts about 690 words with its sentences split, not 660 — planner's default: sentences stay split and the count is reported, because the user said "No hard cap".

## What to build
"Replan based on plans/EVAL.md", "It’s way too wordy. I don’t like it": "The most important thing is to make the planner agent definition align with our research. The leaner text is related to that", so the trial patch's planner rules, then its other agent text, are rebuilt lean, and guideline rule 4 is reworded to match.

## Done when
1. The user reads `plans/before-after.md` on a phone, planner passages first, each 2026-12-13 text over the new text with word counts in its heading, and does not find the new text wordy (R1–R8, R12).
2. `docs/agent-style.md` rule 4 reads "Give the reason where it is new", and `git log -1 -- docs/agent-style.md` shows the worker's commit (R9–R10).
3. `plans/style-list.md` fits one phone picture and shows the word counts, what was cut per passage and why (R11).
4. In a scratch worktree with the new patch applied, plain `test/run` and `test/run --only judge-loop` end `PASS <n> tests`; `git apply --check plans/human-input-trial.patch` exits 0 here (R13–R14).

## Facts
Research ran before round 1 (the folder has files and an EVAL), with later passes after rounds 1, 2 and 3 because the user's answers asked for them; tier repo and external.

- The exact text to build, passage by passage: `plans/research/trial-text-middle-ground.md`, headings "Middle-ground text" and "Lean text"; "Lean text" wins where they differ.
- Rule 4's and rule 26's new wording: same file, heading "Rule 4 as committed".
- Word counts per passage (2026-12-13, reworded, drafts) and how words are counted: `plans/research/trial-text-word-counts.md`, heading "Word counts per passage".
- Every string the tests pin; the lean text holds them all, so the patch's tests stay as they are: same file, heading "Pinned strings".
- The script leaves a judged anchor's own entry out only when the anchor is not also under `References:`: same file, heading "Script mismatch".
- Which clauses are cut and why a reader can rebuild each: `plans/research/trial-text-middle-ground.md`, heading "Clause classes".
- Why lean: no source backs the 958-word rewording; a rule was followed 78.0 % without a reason and 77.2 % with one: `plans/research/reasons-in-prompts-online-evidence.md`, heading "Verdicts".
- No test reads `docs/agent-style.md`; rule numbers are quoted elsewhere and stay: `plans/research/reasons-vs-short-resolution.md`, heading "Tests".
- The current patch applies to `4369d7c` (researcher, 1:30 PM ET, 2026-12-14); plain `test/run` in this clone fails on time while `agents/evals/report-writer/ledger.jsonl` is modified (`AGENTS.md`).

## Requirements
Parts from: "The most important thing is to make the planner agent definition align with our research. The leaner text is related to that"

A. The planner's rules in the patch, `agents/planner.md`: serves done-check 1
1. (user, "Leaner, about 660") The pilot bullet and its two sub-bullets (the default folder; "Skip the pilot…") read word for word as passage P1 of "Middle-ground text".
2. (user) The replan lead line and step 1 read as P2; step 2 with its sub-bullets and step 3 read as P3 with "Lean text" items 1 and 2 applied; no `<example>` under step 2.
3. (user) The line-form sentence under `Lines` reads as P4.
4. (default) Nothing else in `agents/planner.md` differs from HEAD; it keeps 6 `## ` headings and holds neither "agent-style" nor "agent definition".

B. The leaner text elsewhere, `skills/judge-loop/`: serves done-check 1
5. (user) `SKILL.md`'s anchors paragraph, changed-line sentence and status sentence read as P5, P6 and P7.
6. (user) `SKILL.md`'s first-turn bullet reads as P8 with "Lean text" item 3: no "owner" note, and the condition "and is not also listed under `References:`" (default, assumed: the text says what the script does).
7. (user) `judge.txt`'s "What counts as a difference" line reads as "Lean text" item 4.
8. (default) The `=== PERSON` sections of `judge.txt` and `filter.txt`, the script and the patch's tests are byte-for-byte as in the current patch.

C. Guideline rule 4, `docs/agent-style.md`: serves done-check 2
9. (user, "Yes, both parts") Rule 4's title and sentences, and rule 26's phrase, become the text under "Rule 4 as committed"; numbers, quotes and links stay; `CHANGELOG.md` gains one line under `## Unreleased`.
10. (user, "Worker edits and commits it") One commit on `main` in this clone holds exactly `docs/agent-style.md` and `CHANGELOG.md`, made after plain `test/run` ends `PASS` in a scratch worktree holding the same change; no push (assumed).

D. Proof the user reads: serves done-checks 1 and 3
11. (user, "Yes, both parts") `plans/style-list.md`, at most 130 words: one line of totals (2026-12-13, reworded, new; passages 1–11 and 1–12); one line per passage naming the clauses cut and why; a line listing guideline rules still broken, or "none".
12. (user, "Full old over new"; "One line each, plus counts") `plans/before-after.md`: planner passages first; each heading carries three word counts; 2026-12-13 text then new text in full; passage 6 reads "Unchanged from 2026-12-13"; the script's copy reads "equals the two sections above".

E. Tests and delivery: serves done-check 4
13. (default) `plans/human-input-trial.patch` is the full diff against the HEAD that holds R10's commit, built in a scratch `git worktree` outside this clone, which is then removed.
14. (default) Before the rebuild, the current patch, `plans/style-table.md` and `plans/before-after.md` are copied to `plans/archive/` with `-2026-12-14` in their names; `plans/style-table.md` is then removed.

also, built after the above: the patch's `CHANGELOG.md` line says the trial text was made leaner; `WORKER_NOTES.md` gives the word count per passage, the apply and discard commands, the base commit and both test result lines.

## Constraints
- Stack as the repo has it: Python 3 stdlib script, bats tests tagged `feature:judge-loop`.
- Outside `plans/`, this clone changes only by R10's commit; the user's five modified files stay uncommitted and untouched; `wiki/`, `settings.json` and `hooks/usage-guard/` untouched.
- The script's behaviour, line forms, output strings and anchor names stay as built.
- No word ceiling: a passage keeps the given text even where its count differs from the research's figure.
- No `claude` session and no `judge-loop.py` command runs outside the tests' stand-in.
- No file under `skills/` or `agents/` names the user's projects.

## Acceptance criteria
- [ ] Done 1 / R1–R4: in the patched `agents/planner.md`, the `## Judged loop` bullet matches P1–P4 as amended, by `diff` against the research text; `grep -c '^## '` is 6; `grep -n "takes at most 4\|<example>"` finds nothing inside that bullet's added lines.
- [ ] Done 1 / R5–R8: the patched `SKILL.md` holds "is not also listed under `References:`" and not "the owner"; `judge.txt` holds no "already said it is not wanted"; `git diff` between the archived patch and the new one shows no change to the script, `filter.txt` or the tests.
- [ ] Done 2 / R9–R10: `sed -n '14p' docs/agent-style.md` opens "4. **Give the reason where it is new.**"; `git show --stat HEAD` lists only the two files; `git status --short` shows the user's five files and nothing else outside `plans/`.
- [ ] Done 3 / R11: `wc -w plans/style-list.md` is at most 130 and its phone picture is one screen.
- [ ] Done 1 / R12: the evaluator shows `plans/before-after.md` as phone pictures and asks the user whether the new text is still too wordy.
- [ ] Done 4 / R13–R14: `WORKER_NOTES.md` quotes both `PASS <n> tests` lines from the scratch worktree; `git apply --check plans/human-input-trial.patch` exits 0; `git worktree list` shows only this clone; the three archived files exist.

## Amendments
- 2026-12-15 "Looks good. I want to test it now. Set that up for me with the worker"
  - [ ] The trial is live for the user to test: `plans/human-input-trial.patch` is applied in this clone (so `~/.claude` serves it), `helper-mcp/stamp-wiki` and `helper-mcp/check-wiki-quotes` have run, and `WORKER_NOTES.md` gives the one command the user runs to start a trial and the command that takes the patch back out. (user) The user starts the trial from that command and it runs.
    Replaces: "I'll test it later" (the trial stays a patch, not applied)
- 2026-12-15 "No, it clearly didn’t work. Send back to the worker, make sure it’s fable"
  - [ ] Running the start command in `WORKER_NOTES.md` brings up the planner ready for an idea, with no folder-trust question or other prompt in the way; the worker shows a picture of that screen. (user) The user sees the planner's first screen from that command.
    Replaces: "Answer \"Yes, I trust this folder\"" as a step the user takes
