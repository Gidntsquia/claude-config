# What the draft code runs in round 1 (0.5.22, commit cb3d8a8)

Answers: how SBH perf counts a slow tick, what a slice can overrun, what runs only at a match's first draft, how the ahead estimate is scheduled, which changes cut round-1 work, what an offline metric for slow ticks could be.

Read Dec 17, 2026, 7:10 PM ET.

## How a slow tick is counted

- `SBH perf` is written by `logRound` (`src/draft/panorama/draft-log.ts:43-56`) when the round label changes; counting is in `tick()` (`src/draft/main.ts:77-81`).
- One step times the whole `step()`: watchPips, the pill-walk slice, warm, panel reads, ahead/advise up to the `runJob` hand-off, screenSig, pollHover.
- It does not time the call's job slices (`src/draft/panorama/sliced.ts:24,28`) nor hidden ticks.
- The threshold is a bare literal: `if (d >= 8) perf.slow++` (`main.ts:81`).
- The tick reschedules at `TICK_S` 0.05 s when busy and `IDLE_S` 0.1 s otherwise (`main.ts:10-11,82`).

## Slices

- `SLICE_MS = 10` (`src/draft/core/slices.ts:1`). `slice()` stops before the step that would cross the limit; a single longer step runs whole.
- Units between yields: one dealt set for the call (`card-deal.ts:147`, `call.ts:194`, `dealt-picks.ts:103`); 40 panels for the pill walk (`pip-read.ts:9`).
- Units that cannot be split and are not timed alone: `ruleCall` plus 3 `cardValue` plus the estimate key before the first yield (`call.ts:245-255`); `pools()` at the first deal (`card-deal.ts:132`); `adviseDraft` over about 60 distinct cards before dealtPickMean's first yield (`dealt-picks.ts:85-92`); `heldOf`, `winCall`, `showAdvice` and `drawPlates` in the last slice's frame (`call.ts:257-263`, `sliced.ts:181`, `draft-screen.ts:195`).

## Work only at a match's first draft

- Pill walk: started by `matchStart` at round 1 set 1 (`draft-screen.ts:137,155-160,237`), 120 ms after the first call shows, one slice a tick inside `watchPips` (`pip-marks.ts:58`, `pip-read.ts:69-81`). 724 ms on 0.5.20. In the 0.5.22 match it did no work (see `round1-slow-ticks-log-0523.md`, "What the log rules out").
- WARM: 4 ticks, one item each: imbueBars, `inputFor`, `gradesOf(tierData)`, `winLetters` (`draft-screen.ts:53-68`); 232 ms together on 0.5.21.
- Lazy caches on the first estimate, inside job slices: card-deal `goodCache` (`card-deal.ts:50`), fit-table `infos` (`fit-table.ts:223`), rule `withMoves`, sequence-model logits.
- Not round-1-only: `forgetPanels()` clears kept panels on every new set and advise (`draft-screen.ts:78,238`); `ownedSlots` scans all of `CLASS_NAMES` for a slot with no cached class (`hud.ts:112-126`).

## The ahead estimate

`ahead()` (`draft-screen.ts:214-228`) runs while the cards are hidden, at most every 250 ms, and starts a job again only when the reads' JSON changed. `runJob` schedules every slice with `$.Schedule(0, go)`: one slice a frame on consecutive frames, independent of the tick, so a tick and a slice can share a frame. One job at a time; a landed set waits for the ahead job (`draft-screen.ts:310`).

The estimate runs whenever a re-roll is left (`call.ts:256`); every round has 1 re-roll and 3 sets, so it is an every-round cost.

## Ways to cut round-1 work, ranked by the code read

1. Narrow or replace the pill walk with `FindChildTraverse` look-ups. Ruled out as the cause of this match's ticks by the log; still the largest one-time step when it does run.
2. A smaller per-tick budget for work inside the tick.
3. `inputFor` as a sliced generator, or hero input packed closer to its unpacked form (vpk room: about 311 KB minified, 567 KB plain).
4. Reuse across the sets of a round: pools, per-card `aloneOf`, `cardValue` totals (`card-deal.ts:50-99`, `dealt-picks.ts:84-108`, `call.ts:170-186`). Proven by golden, yardstick, call:time.
5. Skip the estimate when it cannot change the call: changes what the re-roll box shows.
6. Smaller `SLICE_MS`: spreads, does not cut; the call shows later.

## Offline measures

- `npm run call:time` prints a per-draft mean; nothing measures per-slice or per-tick time offline.
- `scripts/build/__tests__/fake-panorama.ts`: `FakePanel.calls` counts method calls per panel name; `fakeGame` has a fake clock, `run(ms)`, `fire(event)`, `said(kind)`, and `msPerRead`. Its draft HUD has no `abilities` / `slot_signature` tree.
- Candidate metrics: (a) round-1 `over8ms` from the `SBH perf` line of a fake first draft under a per-read cost; (b) the largest count of panel method calls in any one tick of a first draft. (b) does not move with machine load; call:time moved 8.00 to 9.36 between runs.

## Stale note

`/home/jaxon/files/dsbh-wiki/Code-Notes-src.md:320` says the walk runs in 25 ms slices; it uses `SLICE_MS` 10.
