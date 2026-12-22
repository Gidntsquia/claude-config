# Worker notes: trial is live (PLAN amendments 2026-12-15)

## Start a trial
    cd ~/files/loop-trial && claude --agent planner
It opens on the planner's prompt, with no question first. Give the planner an idea whose result you judge by eye. It plans a pilot first; run the worker and evaluator as it says.

## Take the patch back out
    cd ~/files/claude-config && git apply -R plans/human-input-trial.patch && git -C wiki checkout Workflow.md

## EVAL 2026-12-15, fix 1 / amendment 2: the start command opens the planner
- Met. Cause: `~/files/loop-trial` had no entry in `~/.claude.json`, so Claude Code asked its folder-trust question (the trust of `~/files` does not carry to a new folder under it).
- Fix: `python3 skills/run-agent/scripts/trust.py ~/files/loop-trial` (the repo's own tool, the one run-agent uses before each start), exit 0; `~/.claude.json` now has `projects["/home/jaxon/files/loop-trial"].hasTrustDialogAccepted = true`.
- Seen at 1:29 AM ET, 2026-12-15, in a private tmux server (`-L wtrial`, 60x45, closed afterwards): the start command, with `--max-budget-usd 0.50 --max-turns 15` added because the usage guard requires them of a worker, went straight to the banner "@planner · ~/files/loop-trial" and the empty prompt box under the "planner" rule. No trust question, no other prompt. Nothing was typed into it; it was closed with `/exit`.
- Picture: `plans/phone/trial2/planner-first-screen.png` (780x1636, read: banner lines 2-4, prompt line 42, status lines 44-45). Screen text: `plans/phone/trial2/screen.txt`.
- The user's part, not done by me: starting the trial from the command and seeing that screen.

## Amendment 1, 2026-12-15: trial set up
- Met (re-checked this session: `git apply --check -R plans/human-input-trial.patch` exit 0, so the patch is still applied). Patch applied on `fc300e1`, uncommitted; `~/.claude/agents` and `skills/judge-loop` link into this clone, so it is live.
- `test/run --only judge-loop` with it applied: `PASS 40 tests` (previous session).
- `helper-mcp/stamp-wiki` ran (only `wiki/Workflow.md`'s stamp line changed, not committed in `wiki/`). `helper-mcp/check-wiki-quotes` ran: `30/38 quoted lines found verbatim`, exit 1; its output is identical with the patch removed, so the 8 MISSING lines predate the trial.
- `~/files/loop-trial`: empty git repo, `.gitignore` with `plans/`.

## For the evaluator (this round)
- The trust entry stays after the patch is taken out; it is one key in `~/.claude.json` for a folder the worker made. Remove it by deleting `~/files/loop-trial` and its `projects` entry if the trial folder is no longer wanted.
- My check ran with the two budget flags; the user's command has none. The trust question comes before any flag matters, so the first screen is the same.

---

# Earlier: the patch build (its "nothing to run" and "not applied" lines are superseded above)
# Worker notes: the trial patch's agent text made lean, rule 4 reworded (PLAN 2026-12-14, third plan)

The notes of the rewording plan are in `plans/archive/WORKER_NOTES-2026-12-14-reword-trial-patch.md`.

## The patch

- File: `plans/human-input-trial.patch`, rebuilt whole (8 files, 404 insertions, 23 deletions).
- Base commit: `fc300e1` (main's HEAD, the rule 4 commit; not pushed).
- Apply: `cd ~/files/claude-config && git apply plans/human-input-trial.patch`. `~/.claude` links into this clone, so it is live at once. Then `helper-mcp/stamp-wiki`, `helper-mcp/check-wiki-quotes`, `test/run` and `test/run --only judge-loop`.
- Discard: before applying, delete the patch file. After applying and before a commit: `git apply -R plans/human-input-trial.patch`.
- Try it without touching the clone:

      git worktree add --detach /tmp/hit fc300e1 && cd /tmp/hit && git apply --index ~/files/claude-config/plans/human-input-trial.patch
      test/run --only judge-loop && test/run
      cd ~/files/claude-config && git worktree remove --force /tmp/hit

## Word counts per passage (2026-12-13 / reworded / now)

Whitespace-split words, without `>`, `•`, step numbers and `<example>` tags (`scratchpad/ba.py` asserted the first two columns against the research table).

1. Planner: the pilot 75 / 193 / 138
2. Planner: carrying the user's words 62 / 78 / 46
3. Planner: labelling the references 72 / 237 / 153
4. Planner: the form of the lines 11 / 35 / 17
5. SKILL.md: the user's anchors 75 / 104 / 78
6. SKILL.md: a changed line 19 / 42 / 19
7. SKILL.md: what status prints 21 / 31 / 25
8. SKILL.md: a judge's first turn 53 / 74 / 60
9. judge.txt: the examples section 54 / 64 / 64
10. filter.txt: the examples section 54 / 67 / 67
11. judge.txt: what counts as a difference 0 / 33 / 23
12. the script's copy 59 / 141 / 141

Passages 1–11: 496 / 958 / 690. Passages 1–12: 555 / 1099 / 831.

## Test results (scratch worktree outside the clone, removed afterwards)

- Rule 4 change alone on `4369d7c`: plain `test/run` gave `PASS 32 tests`; then committed as `fc300e1`.
- New patch applied on `fc300e1`: plain `test/run` gave `PASS 73 tests`; `test/run --only judge-loop` gave `PASS 40 tests` (8:49 PM ET, 2026-12-14).
- `git diff --cached HEAD | cmp - plans/human-input-trial.patch` printed nothing: the patch file is the tested tree.

## Criteria

- Done 1 / R1–R4: met. The 14 lines the patch adds to `agents/planner.md` equal the research's P1–P4 lines with "Lean text" items 1 and 2 applied (compared line by line, leading spaces stripped; no HEAD line is removed). `grep -c '^## '` gave 6. "takes at most 4" and `<example>` are in none of the added lines (the file's hits at lines 99, 115, 152, 190, 247 are HEAD's, outside the bullet). No "agent-style" or "agent definition".
- Done 1 / R5–R8: met. Patched `SKILL.md`: "is not also listed under `References:`" 1 hit, "the owner" 0; `judge.txt`: "already said it is not wanted" 0. Per-file comparison of the archived patch and the new one: `ARCHITECTURE.md`, `filter.txt`, `judge-loop.py`, `judge-loop-person.bats` the same; `CHANGELOG.md`, `planner.md`, `SKILL.md`, `judge.txt` changed.
- Done 2 / R9–R10: met. Line 14 opens "4. **Give the reason where it is new.**"; `git show --stat HEAD` lists `CHANGELOG.md` and `docs/agent-style.md` only; `git status --short` shows the user's five files only.
- Done 3 / R11: met. `wc -w plans/style-list.md` gave 130; its picture `plans/phone/sl/sl.png` is 780x1116, under one 780x1688 screen, and was read: totals, 12 lines, the rules line.
- Done 1 / R12: the worker's part is met; the question to the user is the evaluator's. `plans/before-after.md` rendered to 14 pictures in `plans/phone/ba/`; pictures 1 and 4 were read (title line, the labelling passage with its counts 72 / 237 / 153, old text over new).
- Done 4 / R13–R14: met. Both PASS lines above; `git apply --check` exit 0; `git worktree list` shows this clone only; `plans/archive/` holds `human-input-trial-2026-12-14.patch`, `style-table-2026-12-14.md`, `before-after-2026-12-14.md`; `plans/style-table.md` is removed.

## Launch (for the evaluator)

Nothing to run. Show `plans/before-after.md` as phone pictures (`plans/phone/ba/ba-p1.png` to `ba-p14.png`, or `phone-shot.sh plans/phone/ba/ba md plans/before-after.md`) and `plans/style-list.md` (`plans/phone/sl/sl.png`).

## For the evaluator

- Rule 26 after the literal replacement reads "A number, limit or path in a script (a comment), or in a prompt where rule 4 calls for one has a comment or clause saying why…". The phrase is the plan's, put in as given; the sentence reads awkwardly.
- Indentation in `agents/planner.md` follows the research blocks (sub-bullets 4 deeper than their parent, steps at 6 spaces, step sub-bullets at 9); the test's `    1. ` strings still match.
- P4 stays a sub-bullet of `Lines`, as in the previous patch.
- P6's sentence is appended to the "Judge mode:" bullet of step 2, where the 2026-12-13 patch had it.
- Passage 3 counts 153 against the research's 171 less the two cut clauses; no ceiling applies.
- `plans/style-list.md` names rule 36 (evaluations on the planner's model) as still broken, left out on the user's word; nothing ran the planner.
- The patch's `CHANGELOG.md` line ends "…were then made leaner: a reason stays only where a reader without it would act differently (`docs/agent-style.md` rule 4)."
- `before-after.md` passage 12 reads "Equals the two sections above (one text for the judges, one for the second session)."

## 2026-12-15 4:57 PM ET: "Apply the newest planner definition. I'll test it live with my next project"

- Met, no change needed: the patch was already applied (`git apply --check -R` exit 0, newest patch file), and `~/.claude/agents/planner.md` is this clone's file. `test/run --only judge-loop`: PASS 40 tests.
- Left uncommitted, because the user is still testing it; take-out command is at the top of this file.
