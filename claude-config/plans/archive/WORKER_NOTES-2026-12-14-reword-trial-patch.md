# Worker notes: the trial patch's agent text reworded to the guidelines (PLAN 2026-12-14)

The notes of the plan of 2026-12-13 are in `plans/archive/WORKER_NOTES-2026-12-13-human-input-trial.md`.

## The patch

- File: `plans/human-input-trial.patch`, rebuilt whole (8 files, 415 insertions, 22 deletions). The 2026-12-13 version is `plans/archive/human-input-trial-2026-12-13.patch`.
- Base commit: `4369d7c` (main's HEAD).
- Apply: `cd ~/files/claude-config && git apply plans/human-input-trial.patch`. `~/.claude` links into this clone, so it is live at once. Then `helper-mcp/stamp-wiki`, `helper-mcp/check-wiki-quotes`, `test/run` and `test/run --only judge-loop`.
- Discard: before applying, delete the patch file. After applying and before a commit: `git apply -R plans/human-input-trial.patch`.
- Nothing is committed and no file outside `plans/` changed.
- To try it without touching the clone:

      git worktree add --detach /tmp/hit 4369d7c && cd /tmp/hit && git apply --index ~/files/claude-config/plans/human-input-trial.patch
      test/run --only judge-loop && test/run
      cd ~/files/claude-config && git worktree remove --force /tmp/hit

## What the patch does

Script behaviour is as built on 2026-12-13 (see the archived notes, "What the patch does"). Changed in this round:

- `agents/planner.md`, under the `## Judged loop` bullet: one pilot bullet (4 sub-bullets: what a pilot plan holds, the default folder with its reason, the skip rule, what a skip writes), then a lead bullet with steps 1 to 3 (carry the user's words, label each reference, time limit then lines), an `<example>` of the labelling question under step 2, and the line form in a sub-bullet of `Lines`. Still 6 `## ` headings.
- `skills/judge-loop/SKILL.md`: "the user's anchors" throughout; the "Never write, edit or delete" sentence is now "Leave those lines as the plan has them ... a change to one comes from the user, through the plan"; `person anchors` and "the owner" are each explained once.
- `prompts/judge.txt` and `prompts/filter.txt`: the third `=== PERSON` line, each in its own terms with a "because"; `judge.txt` gains one line under "What counts as a difference".
- The script: `PERSON_TEXT` is now one text per prompt (`judge`, `filter`), each equal to its template's section; `person_blocks` picks by whether the prompt has a `CLAIMS` section. No other code change.
- `CHANGELOG.md`: the patch's line names the rewording.

## Test results (scratch worktree of `4369d7c` outside the clone, old patch applied, then reworded)

- Wording tests changed first; plain `test/run` then gave:

      FAILED judge-loop: the skill and both prompt templates name the person's lines, and the script's own text equals the templates'
      FAILED judge-loop: the planner plans a pilot first unless the user says otherwise, carries the user's words and labels every reference
      FAIL 2 of 73

- After the rewording: `test/run --only judge-loop` gave `PASS 40 tests`; plain `test/run` gave `PASS 73 tests` (12:53 PM ET, 2026-12-14).
- Before that pass, plain `test/run` gave `FAILED time: run took <11 to 19> s (limit 10 s)`, `FAIL 1 of 74`, seven times, with every test passing. The machine's load was 4 to 6 on 4 cores: another session's `cargo test` and `rustc` in `terminal-pet` (233 % and 91 % CPU in `ps`). The pass came when that load fell. The new R6 test costs 0.4 s (`test/results/test-times.txt`).
- The patch file equals the tested tree: `git diff --cached 4369d7c | cmp - plans/human-input-trial.patch` printed nothing.

## Criteria

- Done 1 / R1–R6: met. `plans/before-after.md` shows the old and new `SKILL.md` sentence and both `=== PERSON` lines; `grep -n "Never write"` on the patched `SKILL.md` found nothing (the test asserts it too); the script's two texts equal the templates' sections, compared by the new test (its python compares them with `!=`).
- Done 1 / R7–R13: met. Read in the patched file: one pilot bullet, steps `1.` to `3.`, `grep -c '^## '` gave 6, `verdict` counted 0 inside the bullet, "Skip the pilot" and the "what is wrong" question are there.
- Done 2 / R14–R15: met. `plans/style-table.md` has 53 rows, no empty cell, and "left out by the user" on rule 36 only. Longest added bullet 56 words, longest added sentence 55 (counted per added line of the diff).
- Done 1 / R16: the worker's part is met; the question to the user is the evaluator's. `plans/before-after.md` was rendered with `phone-shot.sh plans/phone/ba/ba md plans/before-after.md` (16 pictures in `plans/phone/ba/`) and pictures 5 and 6 of the current build were read (the labelling passage): heading, both texts, the step numbers 2 and 3 and the `<example>` lines show.
- Done 3 / R17: met, lines quoted above.
- Done 4 / R18: met. `git apply --check plans/human-input-trial.patch` exit 0; `git status --short` lists only the 5 files modified before the session (`agents/evals/report-writer/ledger.jsonl`, four under `skills/weekly-roundup/`); `git worktree list` shows only this clone; the archived patch exists (42641 bytes).

## Launch (for the evaluator)

Nothing to run. Show `plans/before-after.md` as phone pictures (`plans/phone/ba/ba-p1.png` to `ba-p16.png`, or render again with the command above) and `plans/style-table.md`.

## For the evaluator

- "No bullet over 80 words" is counted per list item without its nested items. The existing `Lines` bullet (107 words before either patch) was left as it is; the new sentence about `Rejected:` and `Accepted:` is a sub-bullet of it, so the line form is still "in the `Lines` bullet".
- R6 says the script's copy "equals the two templates", but R3 and R4 make the templates' third lines differ. The script therefore holds two texts and picks by prompt. This is the one code change beyond text.
- R12 drops `Rejected: <path> | Not this`; the test no longer asks for that string. The 2026-12-13 test strings `Rejected: plans/pilot | <words>` and `Accepted: plans/pilot | <words>` are gone too (earlier fault 10: one path pinned inside the line form); the test asks for `Rejected: <path> | <words>` and `Accepted: <path> | <words>`.
- The skip rule sends the planner to steps 2 and 3 (label, then time limit and lines), since step 1 has no pilot to carry.
- The label step opens "when the section will list `References:`", so it asks nothing in a plan without references (rule 11).
- Rule 36 (evaluations on the planner's model) is left out on the user's word; nothing ran the planner.
- In `plans/style-table.md` a cell for a rule met by a count and not by a phrase (rule 30, fault 9) quotes a line and gives the count beside it. `scratchpad/table.py` refused any quote not found word for word in the patched file; the table's quotes keep the files' backticks.
- `plans/before-after.md` shows each line as a paragraph of its own (a bullet as "•"), because the phone renderer drew a numbered step nested under a bullet as a plain bullet; nesting depth is not shown there. The wording is the files'.
- The planner's `<example>` sits indented under step 2 so the list goes on after it; the file's other examples stand at the left margin.
