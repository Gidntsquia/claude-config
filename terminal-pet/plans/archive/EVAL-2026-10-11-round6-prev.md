# Eval — 2026-10-11 — Real-dog roll-over flipbook, profile dog, squid guest fits the yard
Verdict: rerun worker

## Fix next
1. Squid guest too small: user wants ≈ 80% of the dog's height (dog-hosts-squid.png / live visit).
2. Live `p` roll: time per pose feels wrong and the dog seems to pause mid-roll (live roll at 120x40).
3. Seated hind legs look much thicker than the walking dog's hind legs (dog-seated-vs-standing.png).

## Criteria
- [x] R1–R3 flipbook — PASS — user: "Looks right. I need to see the animation live before I can confirm its right" (elapsed 12.55 s; shown -> question 6.37 s)
- [ ] R4 live `p` timing — FAIL — user: "The amount of time in each pose isn't quite right, but the key frames look decent. The dog seems to pause in the middle for some reason" (elapsed 7.38 s; shown -> question 4.16 s)
- [x] R5–R6 profile head / face switch — PASS — fetch loop, user: "Works" (elapsed 9.71 s; shown -> question 8.22 s)
- [ ] R7–R8 profile body/legs — FAIL — comparison image, user: "The back legs when sitting down look much thicker than when its walking. The dog does look more natural, though" (elapsed 8.92 s; shown -> question 5.27 s)
- [x] R9 breed leg length — PASS — live `c`+ball loop, user: "Works" (elapsed 9.27 s; shown -> question line not in history for this last item)
- [ ] R10 squid guest — FAIL — user: "The squid should be bigger, like 80% of the dog height" (elapsed 8.64 s; shown -> question 4.58 s)
- [x] R11–R12 — PASS — three stills dated 20:01–20:43 ET, newer than PLAN.md (18:52); wiki origin/master 6008ef8 "Dog: re-shoot with the chibi, happy profile dog", in sync; Dog.md lines 9/13/53 link them.
- [ ] R13 — BLOCKED (part) — golden test asserts 5248091251924366442 and passes; cat/squid diff empty (0 lines); 3-min `--seed 1 --solo` seated check still running: `bash plans/ev7_checks.sh` (solo section, captures plans/ev7_solo_*.txt).
- [ ] R14 — BLOCKED (part) — `--ascii` run with p/space/f/c through 11 breeds alive, 0 non-ASCII lines; `NO_COLOR=1` run still running (same script).
- [x] R15 — PASS — tests incl. `standing_dog_never_reaches_over_the_doghouse` pass.
- [x] Checks — PASS — cargo test 83 passed, clippy exit 0, fmt exit 0.

## Amended
- Squid guest ≈ 0.8 of the dog's seated height (replaces R10's 0.6).
- Walking dog's hind legs as thick as the seated dog's.
- Live roll without a mid-roll stall, natural hold times (replaces R4 numbers).

## User said
- "Looks right. I need to see the animation live before I can confirm its right"
- "The back legs when sitting down look much thicker than when its walking. The dog does look more natural, though"
- "The squid should be bigger, like 80% of the dog height"
- "The amount of time in each pose isn't quite right, but the key frames look decent. The dog seems to pause in the middle for some reason"
