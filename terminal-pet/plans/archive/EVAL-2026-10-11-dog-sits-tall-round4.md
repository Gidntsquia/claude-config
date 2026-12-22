# Eval — 2026-10-11 — Dog sits tall; squid eyes fit a narrow head; roll-over and chest fixed
Verdict: replan

## Fix next
1. Squid eyes: user wants the eye-size change reverted; eyes now wrong at the sizes that used to be fine, and still wrong in the narrow pane (squid page at 40x40/80x24/120x40/200x50).
2. Roll-over (`p`) still looks weird and is "basically unchanged"; user wants it remade from the ground up.
3. Standing/walking/rolling dog proportions don't match the seated dog the user likes.

## Criteria
- [x] R1 — PASS — three-pane window, left pane seated dog; user: "Works"
- [x] R2 — PASS — same window, dog as tall as the cat; user: "Works" (elapsed 4.36 s (answer -> shown); question emitted 17:46:14.413 ET (shown -> question 2.73 s))
- [x] R3 — PASS — fetch loop window; user: "Works, but the proportions don't look quite right-- the dog lookswrong when its walking / rolling over compared to when its sitting down (which I like)"
- [x] R4 — PASS — same window, nothing under chest (elapsed 4.98 s (answer -> shown); question emitted 17:47:20.601 ET (shown -> question 2.70 s))
- [ ] R5 — FAIL — roll-over loop window; user: "Roll over looks weird still. It's basically unchanged from when I originally said it looks weird. It needs to be remade from the ground up" (elapsed 5.21 s (answer -> shown); question emitted 17:46:41.005 ET (shown -> question 2.71 s))
- [ ] R6 — FAIL — `eyes_fit_the_head_at_all_sizes` and golden pass, but the user rejects the eye change itself (see R7)
- [ ] R7 — FAIL — squid page, 4 sizes; user: "Eyes are totally wrong-- revert the change. The eyes were the correct size at all other sizes, and now they're wrong. A fix for this one obscure bug shouldn't mess up the eyes at all other sizes. The eyes also still don't look right at the particular size." (elapsed 4.09 s (answer -> shown); shown-at 17:47:58.193 ET; question emitted right after, no history line for the last item)
- [ ] R8 — BLOCKED — not run this round; decide with 120x40 visit captures (cat→dog yard, dog→cat room) checking both pets fully visible
- [x] R9 — PASS — `--ascii` and `NO_COLOR=1` dog through p/space/f/c: process alive, no panic
- [x] R10 — PASS — wiki origin/master has 7922a5e "Re-shoot dog images…"; docs/dog-pet.png changed in 9cec593
- [x] R11 — PASS — dog-three-panes.png and dog-full-width.png exist, linked at Dog.md:13,15
- [ ] R12 — BLOCKED — new capture differs from plans/cat-before.txt, but that file's seed/size/timing is unknown; decide by building the pre-change commit and diffing `--pet cat --seed 7 --solo` 120x40 captures taken at the same moment
- Clippy and fmt pass; 77 tests pass.

## User said
- "Roll over looks weird still. It's basically unchanged from when I originally said it looks weird. It needs to be remade from the ground up"
- "Works, but the proportions don't look quite right-- the dog lookswrong when its walking / rolling over compared to when its sitting down (which I like)"
- "Eyes are totally wrong-- revert the change. The eyes were the correct size at all other sizes, and now they're wrong. A fix for this one obscure bug shouldn't mess up the eyes at all other sizes. The eyes also still don't look right at the particular size."
