# Eval — 2026-10-04 — squid-pets visit, play, toss things; key presses stack
Verdict: rerun worker

## Fix next
1. README says nothing about `v`, `--solo`, visits, messages or stacking (grep finds 0 matches). Only `--help` was updated.
2. Own-visit timing and cooldown, see Amendments: today one squid visits and then the other visits right after.

## Criteria
- [x] `v` exit, never in two panes — PASS — 151 frames at 0.2 s, 0 frames with the guest's colors in both panes; A showed "Out visiting!"
- [x] Guest in own colors + arrival text/tag — PASS — blue-ringed colors in red B; "A blue-ringed friend is here!" ~3 s; `guest` tag seen
- [x] blue-ringed rings + flash on guest — PASS — user: Works (visits)
- [x] ≥3 play moves per visit — PASS — user: Works (visits)
- [x] Ends ~20 s, `v` recall — PASS — guest came home after about 20 s; recall judged by user: Works
- [ ] Own visit within 5 min — REPLACED by amendment (user wants 20–30 min)
- [x] kill -9 both ways — PASS — B killed: A home in 1.3 s; A killed: guest gone from B in 0.8 s, B kept running; relaunch found neighbors
- [ ] Three squids, shrink to fit — NOT CHECKED (out of command budget); tests don't cover it
- [x] "No one around..." alone — PASS — seen when no neighbor was reachable
- [x] Fish send + "Yum!", rate limit — PASS — user: Works; unit test fish_send_is_rate_limited
- [x] Ink "Eep!", bubbles — PASS — user: Works; ink unit test
- [x] f/p/space layer — PASS — user: Works
- [x] `p` extend + quiet cap — PASS — user: Works; unit test presses_stack_extend_and_cap
- [ ] Solo `--seed 42` matches the old build — NOT CHECKED
- [x] `--ascii` / NO_COLOR host with guest — PASS — `NO_COLOR=1 --ascii` host with guest: 0 non-ASCII, 0 color escapes
- [ ] `--help` and README — FAIL — `--help` is good; README has none of it
- [x] Tests/clippy/fmt — PASS — 38 tests, clippy and fmt clean. Idle CPU not measured
- [x] Installed binary current — PASS — `squid-pet --help` is the same as the release build and lists `v`

Note: socket paths over ~108 chars make it fall back to solo, as req 3 allows.

## Amended
- Own visits every 20–30 min, not 60–120 s; no own visits for 10 min after any visit, as guest or host.

## User said
- "Standard visits happen a bit too often. Also, if a squid has visited another or been visited, it shouldn't visit again for a little while. Currently, one squid visits and then the other squid visits immediately after"
- Timing: "20-30 minutes, 10 minute cooldown"
