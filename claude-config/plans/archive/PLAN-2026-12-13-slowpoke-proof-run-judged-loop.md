# Spec: Make the Slowpoke proof run of the judged loop, with real pictures on the round page

## Ask
"Replan based on plans/EVAL.md". From that file, the user's words: "Slowpoke wasn’t made, so this is a fail. I also don’t see the heron picture we ended up making".

Carried from the archived plan (`plans/archive/PLAN-2026-12-12-standard-worker-judge-converging-loop.md`), still standing:
- Proof task: "Option 1, let's do a slowpoke pokemon" (Option 1 = "Another terminal-pet animal").
- Stop rule: "Pass or time limit reached".
- Anchors: "The worker makes the anchor images at the beginning".

This session:
- Who makes the Slowpoke run: "This worker does it all".
- The capybara plan in terminal-pet: "See previous". Reading confirmed: "Yes, that reading (Recommended)" (the capybara plan stays untouched; the worker builds Slowpoke in a separate git worktree of terminal-pet, branch `slowpoke`, with its own plans/ folder holding the loop section).
- What the round page carries: "The real Slowpoke run's pictures (Recommended)".
- How the user tells it is right: "Round page on my phone (Recommended), Live pet in a terminal, A recording of each animation".
- Time limit: "2h (Recommended)".
- The judges' line: "Option 1 and 2". Reading confirmed: "Yes, that line (Recommended)" (the line under `Wanted:` below).
- Animations: "What every pet shares" (replaces "Yes, every animation the pets have").

Open: none.

## What to build
"Replan based on plans/EVAL.md", "Slowpoke wasn’t made, so this is a fail. I also don’t see the heron picture we ended up making": this worker itself makes the Slowpoke pet in a terminal-pet worktree through the judged loop, and the round page the user is shown carries that run's real pictures.

## Done when
1. `/home/jaxon/files/terminal-pet-slowpoke/plans/loop/results.tsv` holds judged candidates and `status` there prints a pass or `stopped: time limit` (R1–R9).
2. The user opens the round page on a phone and sees, per round, Slowpoke pictures beside the official artwork (R10–R12).
3. The user runs the Slowpoke pet in a terminal and opens one recording per animation (R13–R14).
4. terminal-pet's own `plans/PLAN.md` and `plans/EVAL.md` are unchanged (R1).

## Facts
Research ran before round 1 (the folder has files and an EVAL); tiers repo and external. All of it: `plans/research/slowpoke-replan.md`.

- Nobody was assigned the run: the archived plan left it to terminal-pet's planner and nothing started it (heading "C.").
- No heron picture was ever made; "heron" is text in `test/fixtures/judge-loop/two-rounds/`, and the page the user saw had 0 `<img` tags (heading "A.").
- `page` links pictures by relative path (`judge-loop.py` lines 1042–1055), so a copied page loses them (heading "A.").
- terminal-pet: branch `main`, clean, HEAD 0b91570; `plans/` is untracked; its capybara plan's eval says "rerun worker" (heading "B.").
- A new pet's files and the capybara-only recorder `scripts/capy_record.py` (62 ms ticks, 96x22 pane): heading "B.".
- `scripts/check.sh` passed 150 tests on its last run; `cargo test` took 114 s (heading "B.").
- Official Slowpoke artwork URLs, their copyright line and Slowpoke's looks: heading "D.".
- Practices kept from the capybara loop, and the 6-to-8-sheet limit: heading "E.".
- Usage guard: 30 launches a day per project, claude-config at 11 of 30 at 12:41 PM ET on 2026-12-12; `check`, `baseline` and 4 rounds need about 18; only the user lifts the cap (heading "C.").
- Unverified: that loop commands run in the worktree from a claude-config worker session count against claude-config (read from `usage_guard.py:66-78, 320-321`, not observed); R9 builds both outcomes.
- Unverified: the recorder's run time (`scripts/capy_record.py:35-46` read, not run; its windows add up to about 80 s for 10 animations); no requirement rests on it.

## Requirements
Parts from: "Slowpoke wasn’t made, so this is a fail. I also don’t see the heron picture we ended up making"

A. The Slowpoke run: serves done-checks 1 and 4
1. (user, "Yes, that reading") `git -C /home/jaxon/files/terminal-pet worktree add /home/jaxon/files/terminal-pet-slowpoke -b slowpoke`; all Slowpoke work happens there; nothing under `/home/jaxon/files/terminal-pet/plans/` changes, and `slowpoke` stays unmerged.
2. (user, "This worker does it all") The worktree's `plans/PLAN.md` holds a title line and this plan's `## Judged loop` section copied word for word; every `judge-loop.py` command runs with the worktree as working folder.
3. (user, "let's do a slowpoke pokemon") `--pet slowpoke` exists: `src/slowpoke.rs`, `src/slowpoke_art.rs`, a `Kind` variant, an entry in `Kind::ALL`, the name in `--pet` help; pink body, cream snout, white-tipped tail, curled ears, blank eyes.
4. (user, "What every pet shares") Slowpoke has yawn, look left, look right, stretch and nap as idles, one space-key action and one treat on f (assumed: space dips its tail to fish; the treat is a berry).
5. (default, research E) `scripts/pet_record.py --pet slowpoke --out DIR` records at 62 ms ticks in a 96x22 pane and writes one PNG sheet in each of 7 subfolders: `still`, `yawn`, `look`, `stretch`, `nap`, `space`, `treat`.
6. (default, research D) The two official pictures named under `References:` are downloaded into the worktree's untracked `plans/ref/` from the PokeAPI `official-artwork/79.png` and `home/79.png` URLs; they are never committed.
7. (user, "The worker makes the anchor images at the beginning") Before `check`: `wrong-damaged` is the first Slowpoke sheets with the eyes removed, `wrong-offsubject` the capybara's sheets from the same recorder; no `ref-*` anchor (assumed: the artwork is not a terminal sheet).
8. (user, "Pass or time limit reached"; "2h") The worker runs `check`, `baseline`, then rounds of 3 candidates, one change per candidate, until `PASS` or the `stopped: time limit` line; a failing verdict is the next round's task.
9. (default) If a loop command is refused with `blocked by usage-guard`: the worker stops the rounds, runs `page`, and writes the kept best and the refused line in WORKER_NOTES.md; else: the loop runs on as R8 says.

B. Pictures on the round page: serves done-check 2
10. (user, "The real Slowpoke run's pictures") In `skills/judge-loop/scripts/judge-loop.py`, `page` writes each picture piece and reference into `page.html` as a data: URI, so the page shows its pictures when copied alone to another folder.
11. (default) A quick test, added first and seen to fail: `page` on a state whose candidate output is a PNG gives a page holding `<img src="data:image/png;base64,` and no relative picture path.
12. (user, "Round page on my phone") After the last round `page` runs in the worktree; WORKER_NOTES.md names `/home/jaxon/files/terminal-pet-slowpoke/plans/loop/page.html` as the page the evaluator shows, in place of any fixture page.

C. What the user checks by hand: serves done-check 3
13. (user, "A recording of each animation") `scripts/pet_record.py --pet slowpoke --gif DIR` writes one GIF per animation at 62 ms a frame; the kept best's seven are in the worktree's `plans/recordings/`.
14. (user, "Live pet in a terminal") WORKER_NOTES.md gives the one command that runs the Slowpoke pet from the worktree and the key for each animation.

also, built after the above: a `CHANGELOG.md` line under `## Unreleased` for the page change; the `skills/judge-loop/SKILL.md` sentence on `page` updated to say pictures are built in.

## Judged loop
Mode: judge
Wanted: A Slowpoke Pokémon terminal pet, recognisable at a glance: pink body, cream snout, white-tipped tail, blank vacant eyes; it looks like the official Slowpoke artwork in every frame of every animation, and every animation reads as that slow, dopey animal moving naturally.
Capture: /home/jaxon/files/terminal-pet/plans/r8/venv/bin/python -I scripts/pet_record.py --pet slowpoke --out "$LOOP_OUT"
Guard: scripts/check.sh
Time limit: 2h
References: plans/ref/slowpoke-official.png, plans/ref/slowpoke-home.png

## Constraints
- terminal-pet worktree: Rust as the repo has it, `scripts/check.sh` passing on every kept candidate; recorder in Python run with the existing venv.
- claude-config: Python 3 stdlib; plain `test/run` ends `PASS <n> tests` (in a clean worktree of HEAD when the user's uncommitted `ledger.jsonl` trips the 10 s limit).
- No file under `skills/` or `agents/` names terminal-pet, Slowpoke or the capybara (`test/quick/installed-text.bats`).
- `settings.json` and `hooks/usage-guard/` stay untouched; only the user runs `guard allow`.
- No judge sees another candidate, an earlier round or a score.
- Commits in the worktree go to branch `slowpoke` only; no push, no merge.

## Acceptance criteria
- [ ] Done 1 / R1–R2: `git -C /home/jaxon/files/terminal-pet worktree list` shows the `slowpoke` worktree; its `plans/PLAN.md` has `## Judged loop`.
- [ ] Done 1 / R3–R5: in the worktree the recorder writes 7 subfolders, each with a PNG showing a pink pet; `scripts/check.sh` exits 0.
- [ ] Done 1 / R6–R7: `plans/ref/` holds both pictures, `git status` there lists neither; `plans/loop/anchors/` holds both `wrong-*` anchors and `check` ended clean.
- [ ] Done 1 / R8–R9: `judge-loop.py status` in the worktree prints a pass or the `stopped: time limit` line, or WORKER_NOTES.md quotes the usage-guard refusal with the kept best.
- [ ] Done 2 / R10–R11: `test/run --only judge-loop` ends `PASS`; the worktree's `page.html`, copied alone to a scratch folder, still shows its pictures.
- [ ] Done 2 / R12 (evaluator, with the user): phone pictures of that page show Slowpoke sheets beside the official artwork in every round; the user says whether the result is accepted.
- [ ] Done 3 / R13–R14: `plans/recordings/` holds 7 GIFs; the command from WORKER_NOTES.md starts the pet and each key plays its animation.
- [ ] Done 4 / R1: `/home/jaxon/files/terminal-pet/plans/PLAN.md` still opens with the capybara title and has no `## Judged loop`.
