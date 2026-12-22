# What the mod's polling costs (0.5.1 to 0.5.20 logs)

Answers: how expensive is the draft-open poll, ms per hidden tick, share of a frame, which of the three polling scripts costs most, which polls could go with an open event and which must stay, how to prove a tick change changed no call.

Researched Dec 16 2026, 7:56 PM ET, from `src/` and `logs/console-*.log`. No game run.

## What the hidden poll does

- `visible(ctx)` is one read, `ctx.visible`, in a try/catch; no tree walk. `ctx` is the draft layout's root (`CitadelItemDraftPanel`), taken once at load (`src/draft/panorama/panels.ts:10`, `:42-45`; `scripts/build/main.ts:37-40`).
- A hidden tick (`src/draft/main.ts:13-28`): on the first one `hideCall()`; then `pipTrack(true)` only while `state.pips.job` is set (ability points still owed after a draft; it reads the 4 cached pill slots at most every 250 ms, `pip-marks.ts:212-223`); then the counters; rescheduled after 0.25 s.
- The draft script loads once per game session (1 `SBH start` per log; `logs/console-2026-12-09-1357.log` has one start and 6 matches) and polls hidden at 4 a second through every match and between matches. One perf line counts 24,596 hidden ticks over 6,350.5 s between matches. Whether it also runs in non-Street-Brawl matches is not shown by the logs.

## Measured cost

Source: 68 unique `SBH perf` lines with hidden fields, 11 logs, 17 matches, builds 0.5.1 to 0.5.20 (five duplicate files removed by `(t, round, steps)`). `SBH perf` is written by `logRound` (`draft-screen.ts:67-80`) when the round label changes, so a session's last round is never logged and hidden time between matches lands in the next match's first line. `Date.now()` counts whole ms, so per-tick figures are coarse; no worst single hidden tick is logged.

| | Hidden (waiting) | Visible (draft open) |
|---|---|---|
| Ticks | 64,090 | 23,492 |
| Script time | 6.0 s | 189.4 s |
| Mean per tick | 0.094 ms | 8.06 ms |
| Share of a 16.7 ms frame | 0.56% | 48% |
| Worst | 0.873 ms (a round's mean, 0.5.5) | 1,652 ms (one step, 0.5.12) |
| Wall time | 16,958 s | not logged |

- Hidden: 3.78 ticks a second, 0.355 ms of script per hidden second, 0.036% of wall time, about 0.35 s of script per match. Per match 779 to 4,768 hidden ticks, 44 to 920 ms. Builds 0.5.13 to 0.5.20 run 0.03 to 0.05 ms a tick.
- Visible: 972 steps (4.1%) took 8 ms or more. 0.5.20: 933 steps, mean 14.12 ms, max 873 ms, 17 slow. The spikes come from computing the call and the pill searches, not from polling.
- Hidden polling is about 3% of the draft script's logged time (6.0 s of 195 s).

Command: `grep -o 'SBH perf.*' logs/console-*.log plans/console-2026-12-09-1031.log | grep hidden`, deduplicated and summed in Python.

## The delay the poll adds

The draft turning visible is seen on the next tick: up to 0.25 s, about 0.125 s on average, before the first `step()`. No log line measures it. `SBH draft` `ms` (first sight of the set's names to the call) has a median of 2.1 to 2.5 s, mostly the card-reveal wait; `engineMs` a median of 83 to 737 ms.

## The other two polling scripts

Neither logs its own cost.

- Names (`src/names/sb_helper_names.js:26-79`): attached to the item tooltip, `popup_sell_max_items.xml` and each `hud_quickbuy_entry.xml`. 0.03 s in the tooltip (33 a second), 0.2 s elsewhere, for as long as each panel exists. A tooltip tick reads `paneltype`, `BHasClass('TooltipVisible')`, 2 `FindChildTraverse` and walks up to 40 `GetParent` calls (`src/shared/panel_walk.js:9-19`). By reads per second it is likely the largest always-on poll; unmeasured.
- Imbue (`src/imbue/sb_helper_imbue.js:56-93`): attached to `popups/popup_activated_ability_selection.xml`. 0.1 s, never stops; 2 reads while the picker is closed.
- Unverified: how many copies of the names script run at once and whether tooltip panels are destroyed on close (needs a game run or a count line).

## What could go with an open signal and what stays

Could go: the 0.25 s hidden `visible(ctx)` loop (`main.ts:32-35`); with their own signals, the imbue script's closed check and the names script's `TooltipVisible` check.

Stays a poll whatever signal exists:

- `pipTrack(true)` while `state.pips.job` is set: pill marks outlive the draft.
- Inside an open draft: set changes and the card reveal, the pip retries, `pollHover` (plate mouse events sometimes never fire, Code-Notes-src.md:309), bonus asks one move per tick, the 0.1 s idle steps of the buy phase.

## Events the mod uses today

None of `$.RegisterForUnhandledEvent`, `$.RegisterEventHandler`, `GameEvents`. `SetPanelEvent` adds `onmouseover`/`onmouseout` on the plates (`plates.ts:229-230`); `$.DispatchEvent('DispatchPanelEvent', …)` sends the bonus ask (`bonus-tooltip.ts:35`). The crash list is enforced in `scripts/build/main.ts:71-78`: the build throws if the stylesheet or a shipped script names `CitadelPurchaseModItem`, `CitadelShopModIconClickedInPurchasePanel` or `SetFocus`.

## How earlier plans proved a tick change

`npm run golden -- --diff` (about 52 s) and `npm run yardstick` (about 15 s) show no call changed; `npm run check`; the build's decompile-back check; then `SBH perf` hidden fields, no `SBH fail` and a call per draft in the user's next match log. Golden replays logs, so it cannot see open-to-first-step timing. `hiddenTicks`, `hiddenMs` and `hiddenS` stay logged with their meaning, since every `SBH` line stays until the full release. The reason for the change goes in `Code-Notes-src.md` in the same change.
