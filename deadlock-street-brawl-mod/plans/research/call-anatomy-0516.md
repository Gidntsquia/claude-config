# What today's call is made of (0.5.16)

Answers: which hardcoded constants are in the rule call and where each came from, is the fit the rule with extra steps, the 54 fit inputs and their weights, what vendor/app supplies, what the mod reads at draft time, which display numbers depend on the rule, packed table sizes, where a new scorer plugs in, why earlier replacements lost.

Researched Dec 15, 11:14 to 11:15 PM ET. Scratch script: `/tmp/claude-1000/s/831614529206/scratchpad/w.mts`.

## Hand-set constants

20 feed the call, 6 more only affect display.

- Tier (3), all by hand: `BRAWL_WEIGHTS.tier` 1.0 (`vendor/app/src/brawl/engine.ts:28`); `legendaryS` 4 (`:42`; `scoring-0-5-8.md:55` found no evidence for it); `RARE_PER_CARD` 4/27 (`:55`).
- Enhanced (13), all by hand: `enhanced` 0.6, `enhancedCarry` 0.15, `enhanced800` 0.9, `enhancedCarry800` 0.6 (`engine.ts:33-36`); `ENHANCED_STAT_MULT` 1.25 (`:47`, labelled "UNVERIFIED" in its own note); `ENHANCED_PER_CARD` 3/27; `ENHANCED_MIN_PICKS` 200, `ENHANCED_FLOOR_MARGIN` 0.05, `ENHANCED_FLOOR_ORDER` 0.1, `ENHANCED_SOUGHT` 1.5 (`:87-99`); `ENHANCED_FLOOR` 0.5 (`kit.ts:125`); `ENHANCED_PRIOR_MATCHES` 200 (`src/draft/core/scoring.ts:29`); the "Enhanced beats" times 10 (`rule.ts:132`).
- Bonus item (1): `BONUS_NAMED_MAX` 6 (`bonus-value.ts:6`).
- Context (19), by hand: in `scoring.ts` `POPULARITY_WEIGHT` 0.2, `UNBACKED_SHARE` 0.75, `WIN_PER_POINT` 0.3, `BUILD_FIT` 0.25, the backing formula, `WIN_PRIOR_MATCHES` 500; in `engine.ts` `winLift` 1.0, `kit` 0.3, `counter` 0.5, `synergy` 0.5, `active` 0, `upgrade` 0.15, `dup` 1.0, `WIN_SHRINK_FRAC` 0.05 with floor 200, `MIN_PAIR_MATCHES` 20, `MIN_VS_MATCHES` 50, `MAX_ACTIVES` 4, `ACTIVE_OVERFLOW_PENALTY` 0.5.
- Tie and re-roll (6): `TIE_MARGIN` 0.3 (measured on the Fit holdout); `REROLL_MARGINS` [0.25, 0.05] (measured by the loop); `REROLL_DEALS` 600 and seeds; `CLOSE_CALL_CENTS` 10; `REROLL_GAIN_THRESHOLD` 0 (unused by the fitted call).
- Display only: `SIGN_CUTS`, `HERO_GRADE_TENTHS`, `IMBUE_MIN_MATCHES`, tier-list `W_WIN`, `W_USE`, `PRIOR`.
- Fit recipe (training, not shipped): `L2` 16, `PAIR_SCALE` 1, `SHIP_SES` 2, `MIN_PAIR_SETS` 200.

## The fitted score

- 54 direct inputs (`pairedCardsOf`, `src/draft/core/fit-table.ts:46-66`), plus a per-card term, a per-hero-card term and enemy and owned pair terms.
- Inputs 0 to 14 are the rule rows; shipped weight per sd: winLift .390, pop .535, kit .035, counter .077, synergy -.004, tier .503, active .028, upgrade .013, enhanced .514, unbacked -.001, fit .149, beats -.003; dup, pair and bonus are dead (sd 0).
- 15 to 34 tier by round; 35 to 46 tier by re-rolls left; 47 owned items in the same slot (.130); 48 tier above the best other card (.468); 49 rule score above the best other card (.041); 50 and 51 set 2 or 3 times tier (-.903, -1.718); 52 owned Enhanced count times tier (.237); 53 owned Enhanced count times Enhanced (.167).
- Inputs are standardised, so a hand weight that only scales one row (0.2 popularity, 0.5 counter, 1.0 tier) has no effect on the fitted call. Hand numbers still matter in rows that mix terms (winLift, enhanced, unbacked, beats), in the shrinkage priors, and in input 49 and the GRU behind the "fit" row.
- Spread within a set on the 45,019 Fit sets: total 1.244; rule rows together 0.930; win, pop, kit, unbacked 0.684; tier inputs 0.507; enhanced inputs 0.516; card and hero-card terms 0.241; pairs 0.154.

## Is it "the rule with extra steps"

Half right.

- Frozen Y1: random 34.71; the rule alone 58.76; a fit with no rule inputs 68.22; the full fit 70.67.
- About 85% of the gain over the rule comes from fitting to kept cards; the rule rows add about 2.1 to 2.5 points out of sample.
- No input reads item stats or ability numbers. Only `kit` touches them, at weight .035.

## vendor/app

- Code: `engine.ts`, `breakdown.ts`, `tierlist.ts`, `abilities.ts`, `types.ts`, `kit.ts`; 22 import lines from `@app/*` in `src/`.
- Data: `analytics/brawl/<hero>.json` (item win rates, Enhanced stats, pairs, `vs`) from public all-player Street Brawl data, a 10-day window from the Nov 26 patch, fetched Dec 5 7:14 PM ET; `items.json` and `abilities.json` with the catalog fetched Nov 3.
- One commit, 7851651 (Dec 7, 8:48 PM ET); not refreshed since.

## What the mod reads at draft time

- `Reads` (`src/draft/core/types.ts:15-25`): hero, 5 enemy heroes, cards (name, Enhanced, up to two bonus reads), round, set of the round, re-rolls left, owned item ids, owned Enhanced ids, and a token history of items and ability levels bought.
- Read and unused by the call: ability pip levels and spent points, `can_upgrade` classes.
- Not read: allies, souls, game time.

## Display numbers that depend on the rule

- Hover box: "Context" = counter, synergy, owned-in-slot, Build fit, pairs; "Extra" = Enhanced terms, beats, bonus; "Base item value" = the rest.
- Without the rule's rows these have no source: most of "Base item value" and "Extra", the "Win rate on" line's shrinkage, the bonus value, the fallback call with no table, and `redealt` (it runs `ruleCall` on every dealt set).
- The sign, kept %, tier and Enhanced one-hots and the re-roll arithmetic need only the fitted score.

## Packed data

- `stats` 4,378,068 characters; `model` (the GRU "Build fit") 821,570; `abilities` 510,129; `items` 206,920; `fitted` 79,569; the rest under 30,000 each.
- 56,132 bytes left under the vpk cap. Dropping the GRU (fitted weight .149) frees about 820 kB.

## Where a new scorer plugs in

- `callFor` (`src/draft/core/call.ts:88-95`): `ruleCall`, then `fitCardsOf`, then `scoreSet(m, hero, cards)` (`fit-table.ts:77-83`) returns `{u, p}`, then `fittedCall`. `redealt` (`call.ts:106-140`) uses the same three.
- Offline: the `Scorer` type in `scripts/train/sets.ts`.
- Stays as is: game reads, `card-deal.ts`, the re-roll box arithmetic, plates, the `SBH` log, report, golden, yardstick, `loop:score`, `calls:proof`.

## Files that pin the present call

- `build/golden.json` (regenerated); `data/yardstick-sample.json` (rewritten with `--update`); `data/calls-before.json` (stays as the old side); `data/old-log-calls.json` (unaffected).
- Tests with pinned numbers: `rule.test.ts` 9, `scoring.test.ts` 4, `call.test.ts` 7, `fit-table.test.ts` 8, `plate-text.test.ts` 10, `card-deal.test.ts` 5.

## Earlier changes of basis

- Pick share: 56.0 against 59.8; sparse hero-card cells (median 4 offers).
- Table swap (high-elo tables under fixed hand weights): 51.0 against 58.4; nothing was fitted to the kept card.
- GRU sequence model: still ships as "Build fit"; turning it off cost 0.9 in the rule era.
- Win-rate shrinkage (0.5.7, 0.5.8): became the rule at 58.76; item win rates spread only 1.7 points inside a hero-tier group.
- LightGBM: about 0 out of sample; user, Dec 11: "Let's stick with Logit".
- Every gain came from adding fitted data to the rule (0.5.9 +10.8, 0.5.10 +0.75); each wholesale swap lost.
