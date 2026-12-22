# Probes for the cause of round 1's lag in the 0.5.22 match

Answers: why round 1's ahead estimates took 717 and 754 ms, whether the estimate is heavier with an empty build, what a first estimate costs cold, whether the owned-slot read explains round 1's slow ticks, which fixes have a measured gain and no call risk.

Probed Dec 17, 2026, 7:14-7:16 PM ET. Scratch scripts: `/tmp/claude-1000/s/479656800897/scratchpad/ahead.ts` and `/tmp/claude-1000/s/479656800897/scratchpad/count.mts` (not kept in the repo).

## The estimate is not heavier in round 1

Replay of the 0.5.22 match's drafts through `call-time.ts`'s path, `NODE_OPTIONS=--jitless`, 3 processes:

- Every new set with a re-roll left: 1 estimate, 1,803 generator steps, 600 deals, in every round.
- Warm ms per call: round 1 d1 22-24, d2 29-32, d3 30-34; rounds 2-4 33-48.
- An emptier build is no costlier: d2 with nothing owned 27.4 ms against 28.8 as logged.
- Calls with no re-roll left: 0.4-0.9 ms.

## The first estimate in a process costs more

- First estimate cold: about 35-45 ms over warm (jitless), on whichever set comes first (d2 first: 68.6, then 34.7, 29.0, 30.5; round 2's d6 first: 73.7).
- After it, d2 and d3 still run about 10 ms slower cold than warm (41 against 30).
- With the JIT on: d1 cold 52-66 against 8 warm.

## What the game did with the same work

- In the match, d2 and d3 cost 717 and 754 ms of ahead work, about 25 times the offline cost; round 2's cost 3 to 5 times. d2's `engineMs` was 50 against 10-11 later.
- Set line to draft line: d1 629 ms, d2 1,255, d3 1,222, d4 to d9 597-657. On d2 and d3 the call waited 450-510 ms after the cards landed, behind a running ahead job (`draft-screen.ts:310`).
- Restarts cannot explain it: `ahead()` stops at landing (`draft-screen.ts:309`), and a replaced or cancelled job never reaches `done` (`sliced.ts:9-23`), so its work is not in `aheadMs` at all. Restart counts are not logged.
- The log has blocking particle loads and texture errors at 18:47:50.
- Working cause: the game ran the script 5 to 6 times slower early in round 1 (match-start load, first use of the code). Not proven; the log cannot separate it from restarts.

## The owned-slot read does not explain the slow ticks

- Empty slots are skipped before the class scan (`hud.ts:123`); the scan of all 121 `CLASS_NAMES` runs only on a miss of the kept class.
- A read costs 30 + 22N panel calls for N owned items in the fake Panorama: 30 / 118 / 206 / 294 at 0 / 4 / 8 / 12 owned. Round 1 had 0-2 owned and rounds 3-4 had 6-11, so the read is cheapest in round 1.
- The read runs every 250 ms before the cards land (`draft-screen.ts:216-219`) and goes on every 250 ms for as long as a shown set sits (`:311-313`).
- `pipTrack` (250 ms) does the same work in rounds 1 and 2. `followMarks` and `pollHover` run every tick; round 1 had 11 hover lines against 0-1 later.
- Round 1's mean tick was 2.96 ms against 1.04: every tick was heavier, not one 250 ms job.
- No repeating work in `step()` fits 2.5 slow ticks a second in round 1 and none later. The cause of the 112 stays unknown.

## Fixes with a measured gain and no call risk, ranked

1. Warm one full estimate for the local hero before the first cards: a fifth `WARM` entry (`draft-screen.ts:53-61`) run through `runJob`. Removes the 35-45 ms (jitless) first-use cost from the first real set. `call:time` cannot show it (one warm process); golden and yardstick prove no call changed.
2. Keep the 15 ModIcon panels in their own kept map (`hud.ts:121-122`) in place of 15 `FindChildTraverse` a read: removes 15 of 30 calls at 0 owned, about 30% at 8 owned.
3. Log per draft the ahead jobs started, the ms of cancelled jobs and the longest job (`draft-log.ts:125`), and split slow ticks by what the tick ran.
4. Full slot read only when a cheap signature changes: an upgrade outside the signature is read late.
5. Stop the read once the call is shown: can change a call (a slot that lags a pick).

Fake-Panorama gaps: the fake HUD has no `ModPurchasedPanelUniversal` or ModIcon slots, `FakePanel.BHasClass` is not counted, and the test bundle has an empty `CLASS_NAMES`.
