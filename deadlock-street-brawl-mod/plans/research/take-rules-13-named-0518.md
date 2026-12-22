# Take and re-roll rules scored on the user's 13 named calls

Answers: which take rule gets the user's 13 named calls (win value, pick model, mixes, the band rule), what each changes on unfaulted drafts, agreement with strong players, which re-roll rule gets fresh draft 5, is an owned-item term needed, overfitting on 13 labels, bytes needed.

Researcher, Dec 16 2026, 3:35 to 3:44 PM ET. Scratch: `/tmp/claude-1000/s/717568260078/scratchpad/routes/` (`s1.mts` to `s4.mts`, `hits.py`, `q3.py`, `rows.json`, `out2.txt`, `out4.txt`; session scratch, may be gone).

L1 to L5 = the five calls of `data/named-calls.json`. F<n> = draft n of `report/fresh-0518/index.html`. w = shipped win value; u = pick utility from `data/fit-table.json`; k = rounds left = 6 - round.

After this research the user said of F5: "I've changed my mind; taking enhanced cultists sacrifice is fine, though a reroll would also be acceptable there". Every "F5" miss below is therefore a pass, and each rule's hits rise by one.

## The page's sets

- Infernus (logged, console-2026-12-08-0254.log): drafts 1, 2, 5-12. Kelvin (drafts-new): 3, 4, 13-20. Unfaulted: 1, 6, 7, 8, 10, 11, 13, 15, 16, 17, 18, 19.
- `draftLists(...).fresh(0)` now returns different Kelvin sets from the page's (`drafts-new.jsonl.gz` was rewritten at 2:57 PM ET; the page was built at 3:17 PM from other state). A script has to rebuild the page's sets from the match ids and log draft numbers.
- The shipped call takes Plated Armor on F20 and marks Mercurial Magnum close; the user faulted the mark.

## Take rules: hits out of 13

Every rule except d uses the shipped re-roll decision (re-roll on 6 or more of seeds 1-10).

| Rule | Hits | Misses | Unfaulted changed |
|---|---|---|---|
| a shipped win value | 7 | F2, F3, F5, F9, F12, F14 (and the F20 close mark) | 0 |
| b pick model, highest u | 10 | L1, L4, F5 | 1 (F17 Extra Regen to Extra Charge; the strong player kept Extra Charge) |
| c rule call | 7 | L4, F2, F5, F12, F14, F20 | 0 |
| d 0.5.17 | 5 | L1, L2, L3, F2, F5, F9, F12, F14 | 1 (F1 to re-roll) |
| e w + 0.1u | 10 | F2, F5, F12 | 1 |
| e w + 0.2u | 10 | F2, F5, F12 | 1 |
| e z-sum (lambda 0.187) | 10 | F2, F5, F12 | 1 |
| e w + 0.21 to 0.23 u | 11 | F2, F5 | 1 |
| e w + 0.4 or 0.5 u | 11 | L1, F5 | 1 |
| e w + 1u | 10 | L1, L4, F5 | 1 |
| f win value, pick model's last card left out | 9 | F2, F3, F14, F5 | 0 |
| cp shipped close pair settled by u | 9 | F2, F5, F9, F12 | 1 |
| band, c = 0.037 (Tune tau) | 11 | F2, F5 | 1 |
| band, c = 0.0566 | 12 | F5 (F2 passes by 0.0003) | 1 |
| band, c = 0.074 (2 times 0.037) | 12 | F5 | 1 |
| band, c = 0.089 | 12 | F5 | 1 |
| g w + 0.1 ln kept share | 9 | F2, F5, F12, F14 | 0 |
| g w + 0.4 ln kept share | 11 | F2, F5 | 1 |
| g pooled kept share alone | 11 | L4, F5 | 3 |
| g Borda rank sum | 7 | same as a | 0 |

Band rule: the take is the highest u among cards whose w is at least the best w minus c times k.

Band sweep: c from 0.057 to 0.089 gives 12 of 13 (13 with F5 accepted). Below 0.057 F2 fails; above 0.089 L1 fails; above 0.113 L4 fails too. Lambda sweep: 11 of 13 only in 0.2085 to 0.233 or 0.383 to 0.569.

Researcher's recommendation: the band rule with c = 2 x 0.037 = 0.074: both edges clear, the number is measured on Tune (`win-model-residuals-0517.md`), no new data, only F17 changes.

## Re-roll rules on F5 and L3

No stored-table rule re-rolls F5 (moot now that the user accepts the take).

- Shipped keep-value rule: L3 re-rolls on 10 of 10 seeds (gap 0.84 to 0.92 against keep 0.232). F5 on none (gap -0.057 to -0.125).
- Without the ++ block: same; it also re-rolls F18 on 1 of 10 seeds, where the player kept Torment Pulse.
- No-good-card rule (approximated): L3 10 of 10; F5 no (best pooled share 0.60).
- F4 is re-rolled by the shipped rule; F11 (the user re-rolled) by every rule.

Recommendation: keep the shipped keep-value rule with the ++ block.

## Owned-item term

- Every SetRow in `build/train` has `owned` and `ownedEnhanced` (`scripts/train/sets.ts:42-43`); `rounds/matches.jsonl.gz` has per-player items as [id, enhanced, round from, round until].
- The pick model has 350 `o<owned>|<card>` pair terms of 693. For F9: Extra Spirit with Spirit Resilience -0.08, with Toxic Bullets -0.08; none for Titanic Magazine or Heroic Aura.
- Replay data is thin for F9: Infernus 1,829 Fit sets. Spirit Resilience offered 157, kept 61; with Extra Spirit owned 25/9; with Titanic Magazine 32/13. Toxic Bullets 152/79; with Extra Spirit 32/15; with Titanic Magazine 33/20.
- Round data is not thin: 91,395 Infernus Fit player-matches. An owned-pair term in the round model needs `npm run rounds:fit` (about 3 h with bootstrap).
- Not needed for the 13: the band rule gets F9 through the band (Spirit Resilience in the band, Heroic Aura loses on pick utility).

## Agreement with strong players

16,513 Test kept sets (frozen plus fresh, 524 matches, outside the pick model's Fit window), paired against shipped, SE clustered by match. The match-win check compares players who chose differently, so it is confounded.

| Rule | Agreement | Minus shipped (SE) | Match-win check, points (SE) |
|---|---|---|---|
| a shipped | 61.10 | 0 | n/a |
| b pick model | 71.28 | +10.18 (0.42) | +0.5 (1.9) |
| e w + 0.1u | 67.81 | +6.70 (0.26) | +4.7 (3.0) |
| e w + 0.2u | 69.90 | +8.80 (0.31) | +2.4 (2.5) |
| e w + 0.22u | 69.95 | +8.85 (0.32) | +1.8 (2.4) |
| e w + 0.4u | 70.81 | +9.71 (0.35) | +0.6 (2.2) |
| e w + 1u | 71.62 | +10.51 (0.38) | n/a |
| f | 63.46 | +2.36 (0.16) | +3.9 (4.3) |
| cp | 63.25 | +2.14 (0.16) | +3.4 (4.3) |
| band c 0.037 | 66.29 | +5.18 (0.27) | +1.6 (2.6) |
| band c 0.0566 | 67.91 | +6.81 (0.31) | +3.9 (2.3) |
| band c 0.074 | 68.98 | +7.87 (0.35) | +2.6 (2.2) |
| band c 0.089 | 69.78 | +8.68 (0.37) | +2.3 (2.1) |

Every agreement gain is 20 SE or more. No match-win difference reaches 2 SE; all lean positive.

## Bytes

`build/pak06_dir.vpk` is 7,553,958 bytes (3,228 under the cap). Rules b, e, f, cp and band need no new packed data (the pick table and `win-se.json` are already packed): code in `call.ts` and one constant with an entry in `data/constant-sources.json`. The kept-share table (23,904 bytes) and the Eternus buy-share table (23,414 bytes) do not fit.

## Overfitting on 13 labels

- Lambda's window is 0.025 wide and set by L1 against F12; leave-one-out loses L1 or F2.
- The band's window is 0.057 to 0.089; leave-one-out with a midpoint choice keeps the held-out set in both edge cases (without L1 the midpoint is 0.085, without F2 0.061).
- c = 2 x 0.037 comes from Tune residuals, not from the named sets, so it meets the earlier practice (choose on Fit or Tune, named sets as a pass or miss check over 10 seeds).
- Keep the 12 unfaulted sets and further fresh pages as a hold-out.

## Earlier rankings overturned

- Win-value-first takes miss 6 of the 8 new calls.
- The lambda 0.2 mix misses F2 and F12, so it no longer "passes all named calls most robustly".
- Close-pair misses were treated as cheap; the user faults F3, F14 and the F20 close mark.
- The no-good-card rule and the buy-share route lose their reason (F5 is accepted).

## Not computed

- Unverified: F20's close mark under the band rule. Close is still the bootstrap SE in `closeTo` (`call.ts:66-72`); a mark shown only when the pick model also ranks the runner-up near was not scored.
- Unverified: the band rule on the 453 logged choices, its re-roll agreement (`npm run loop:score`) and `npm run calls:proof`. Not run.
