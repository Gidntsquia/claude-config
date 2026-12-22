# Eval — 2026-11-02 — Capybara round 9: script-driven judge loop
Verdict: replan
phone path

## Fix next
1. The user says none of the poses look like a capybara ("an eldritch horror"), though the Opus judge logged standing r46 and lying r13 as PASS. The judge's PASS does not match the user's eye. See plans/phone/03-poses-r9-p*.png.
2. The judge is noisy: re-running `scripts/capy_judge.sh standing` on the unchanged r46 sprite gave r47 FAIL CAPY=NO.
3. The hand-over GIFs (plans/stills/capy-r9-*.gif, made 2026-10-30) predate the PASS sprites (last change 2026-11-02); the user says they're "not even close".
4. The 12-round cap was not kept: 36 standing lines and 17 soaking lines, plus 4 STUCK lines including two for soaking.
5. No `## Waiting` section in WORKER_NOTES.md; 25 logged rounds have no commit message matching "<pose> r<N>" (some share a commit).

## Criteria
- [x] R1 — PASS — ref/ holds 028, 055, 073, kilby and Berlin frames; README present; no scratchpad paths in the scripts.
- [x] R2/R3 — PASS — evaluator run: new sheet standing-r47.png, one new log line, exit=1 (CAPY=NO on the same sprite that passed as r46).
- [ ] R4/R5 — FAIL — lines parse, but standing has 36 lines (cap 12), soaking 17; soaking has two STUCK lines.
- [x] R6 — PASS — seated tests green; the diff since 6e1cc49 touches only comments that mention seated rows.
- [ ] R7 — FAIL — 25 logged rounds have no matching commit message (e.g. r8/r9 soaking both 809246c; r14/r15 soaking both 6351208).
- [x] R8 — PASS — frame tests green (143 passed).
- [ ] R9/R10 — FAIL — WORKER_NOTES.md has 0 `## Waiting` sections; earlier "NOT COMPLETE" status sections are still in the notes.
- [x] R11 — PASS — CAPY_ANATOMY.md matches the Anatomy section apart from headings and list formatting (wiki push not checked).
- [ ] R12 — FAIL — installed binary is identical and the final table has 3 rows, but the 7 GIFs are from 2026-10-30, older than the final sprites. User on GIF frames: "Nope, see previous. It’s not even close" (plans/phone/02-gifs-p1.png 780x1688, -p2 780x1688, -p3 780x14).
- [x] R13 — PASS — cargo test 143 passed, clippy clean, fmt clean.
- [ ] Ask (worker stays on task until the capybara looks right) — FAIL — final table (plans/phone/01-final-table.png 780x1688), user: "I want to see pictures of the capybara poses"; poses (plans/phone/03-poses-r9-p1.png 780x1688, -p2 780x1688, -p3 780x582), user: "This looks like an eldritch horror. This doesn’t look like a capybara at all. None of them do."

## User said
- "I want to see pictures of the capybara poses"
- "This looks like an eldritch horror. This doesn’t look like a capybara at all. None of them do."
- "Nope, see previous. It’s not even close"
