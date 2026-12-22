# Where the open draft's lag comes from and how to measure it without the game

Answers: why draft steps spike to 800 ms, why the per-set deal estimate cache never hits in game, what a step does on an unchanged tick, how to time callFor offline, the 0.5.20 lag baseline, which speed fixes rank first.

Researched Dec 16 2026, 8:10 PM ET, from `src/draft/`, `logs/console-2026-12-16-1827.log` (0.5.20), `logs/console-2026-12-15-1400.log` (0.5.15) and a scratch benchmark in Node. No game run.

## The slow steps are the calls with a re-roll left

0.5.20 log, 25 `SBH draft` lines (10 drafts, 15 redraws), `engineMs`:

| Kind | Lines | Median | Max | Sum |
|---|---|---|---|---|
| New set, re-roll left | 8 | 784.5 | 1,179 | 6,705 |
| Redraw, re-roll left | 11 | 725 | 1,047 | 8,073 |
| New set, no re-roll | 2 | 36 | | 72 |
| Redraw, no re-roll | 4 | 26 | | 118 |

The 19 calls with a re-roll left are 98.7% of the 14,968 ms. 0.5.15: new sets median 945, max 1,481; redraws median 900. `engineMs` (`draft-screen.ts:274,147`) covers all of `advise`; no field times the 600 deals, `drawPlates` or `say` alone. `revealMs` is null in every line.

The largest step outside a call: the one-time pill walk (`pip-read.ts:50-73`), 22,139 panels in 724 ms in one step (620 ms in 0.5.15). Round 1's `maxMs` 794 is most likely that step (inferred).

0.5.20 `SBH perf` (steps / avgMs / maxMs / over8ms): Round 1 52 / 4.88 / 226 / 1; ROUND 1 759 / 8.95 / 794 / 8; ROUND 2 122 / 50.2 / 873 / 8. `loadMs` 112.

## The per-set cache never hits in the game

Commit 75910a8 keeps the deal estimate for the last set (`estimateOf`, `call.ts:228-253`), checked by `was.grades === side.grades` (`call.ts:237`). `adviceFor` passes `gradesOf(tierData(data), input.items)` (`draft-screen.ts:231`); `tierData` returns a new object on every call (`hero-input.ts:87-89`), so the `gradesOf` WeakMap (`items.ts:20-28`) misses, returns a new Map, and the check always fails. In Node on the game's path: 862 estimates for 862 calls with a re-roll left. With one fixed grades map: 340. The pre-warm in `warm()` (`draft-screen.ts:154`) is wasted the same way. The existing one-computation test passed while the game path missed every time, because it does not go through `tierData`.

## What an unchanged tick does

`step()` (`draft-screen.ts:362-383`): `roundText()`; `watchPips` (`pip-marks.ts:242-265`); `localHero()` (uncached `FindChildTraverse` for TeamFriendly, TeamEnemy, PlayersContainer, then a class check per player, `hud.ts:52-55`); `cardPanels()` (4 uncached `FindChildTraverse` plus 3 for ItemName, `hud.ts:95-104`); `watchCards` and `watchPicks` (class reads per card); `showSet` (`:341-361`) builds `screenSig` (`:297-312`: 9 class reads, `tipsOf` x3, 3 more `FindChildTraverse`, 2 attribute reads, a joined string); then `layout(cards)` (`plates.ts:101-114`) and `pollHover()` (`plates.ts:187`) every tick. A matching signature skips only `advise`. No early exit skips the panel reads. ROUND 1 averaged 8.95 ms over 759 steps, so cheap ticks cost a few ms each; their exact share is unmeasured.

Already spread over ticks: the bonus ask, pip retries, pip tracking and `ownedSlots` (every 250 ms), the plate log. Done in one go: `callFor` with its 600 deals (`call.ts:244-246`, `card-deal.ts`), `drawPlates`, the pill walk, `warm()`.

`state.tick.busy = open && !!key` (`draft-screen.ts:373`): the 0.05 s rate runs from three names read until the key empties, staying on after the pick. The next tick is scheduled after `step()` returns, so a slow step stretches the gap. Unverified: busy and idle step counts per draft; the logs do not split them.

## Timing the call without the game

No command does it today (`package.json` and `loop-tools:package.json` have none; `npm run golden` builds a new input each call, `scripts/report/replay.ts:38-50`, so it cannot see the cache). The scratch benchmark read every `logs/console-*.log` draft through `parseLog` and `readsOf` (`scripts/report/choices.ts:16`), used `slimData(fullData(), '')`, and called `inputFor`, `gradesOf(tierData())` and `callFor` the way the game does:

- 1,306 drafts, 24 logs: 31.94, 30.24, 31.65 ms per draft over 3 runs (noise about ±2.7%), about 40 s a pass, 862 estimates made.
- With a re-roll left 44.6 to 47.1 ms mean; without 2.4 to 2.6 ms.
- With fixed grades: 14.16 ms per draft, 340 estimates.

The game runs the call about 16 times slower than Node on 0.5.20 (median per-draft ratio 15.6 over 19 drafts), 24 times on 0.5.15; `engineMs` also holds slot naming, panel reads, `drawPlates` and the log line.

## Approaches, ranked (none changes a call)

1. Build the grades once so the per-set cache hits: Node call time down 56% over all drafts (41.7 to 18.5 s), 71% on the 0.5.20 log; removes most of the redraw time (8,073 of 14,968 ms of `engineMs`).
2. Spread the 600 deals over ticks: a new set's 785 ms step becomes steps of 50 to 100 ms; the call shows a few ticks later and is the same call.
3. Spread the pill walk over ticks or narrow its roots (724 ms once a match).
4. Keep the `FindChildTraverse` results of `localHero`, `cardPanels` and `screenSig`; skip `layout` on an unchanged tick; a slower idle rate. Each trims the cheap ticks; share unmeasured.

Fewer dealt sets would change calls and is out.

## Proof practices

`npm run golden -- --diff` (about 52 s) and `npm run yardstick` (about 15 s) show no call changed; `npm run check` (oxlint caps function and file length; `src/` files under 400 lines, `draft-screen.ts` is at 383); the build's decompile-back check and vpk caps; a cache-hit test through the game's own path (two advises of one set add 1 to the estimates made); the reason in `Code-Notes-src.md` in the same change. Speed in the game is proven only by the user's next match log.
