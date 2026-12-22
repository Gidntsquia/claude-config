# Is agreement the right measure of the advice (0.5.16)

Answers: does Y1 measure good advice, does following the call go with winning, is the match result on disk, what do other draft advisors measure, log-loss against Y1 as a loop score, how to judge re-roll calls, is imitating high-elo picks a sound target.

Researched Dec 15, 11:02 to 11:03 PM ET.

## Following the call and winning

- Players who kept the model's top card won 53.1% (SE 0.4) against 50.5% (SE 0.7) for the others, on frozen and fresh Test, 18,219 sets (`calls-all-data-review.md:62`, 0.5.15-era call).
- By thirds of players by how often they agreed: 48.4 / 52.2 / 56.0.
- Across 92 cards, over-called cards do not win less when kept (r +0.155; each card's lift SE 4 to 6 points).
- The file calls it "confounded by skill and game state; not causal" and concludes "the result data is too noisy to optimise on" (`:88`).
- Not measured for the 0.5.16 call: `build/loop-score/<commit>.json` rows hold `m, hit, margin, round, hero, tier, enhanced, loss` and no player or `won`.

## The match result is on disk

- Drafts files: match field `win`; `readMatch` sets `won: p.team === match.win` (`scripts/train/replays/read-match.ts:208`); every set row has `won: boolean` (`scripts/train/sets.ts:34`, `:88`).
- Matches with a result: `drafts.jsonl.gz` 1,844 of 1,844, `drafts-fresh` 156 of 156, `drafts-new` 413 of 413.
- `qual-meta.jsonl.gz`: per-player field `w`, 386,888 player-match rows.
- A win-by-agreement script needs `readWindows()` (`sets.ts:189`), the shipped `callFor` per set, then win rate by hit, with a within-player contrast or a logit of `won` on agreement share with hero terms. Minutes to run.

## What other advisors measure

- 17Lands: GIH WR and IWD (win-rate measures, "volatile", "a nudge").
- Firestone: win rate drawn and in deck, pick rate, pick rate in 6+ win runs.
- Draftsmith: a 1 to 55 rating, no accuracy published. Dota Plus: skill-bracket popularity, no accuracy measure.
- Ward et al., arXiv 2009.00655: top-1 against human picks 48.67% (net), 44.54% (heuristic), 107,949 drafts.
- UrzaGPT, arXiv 2508.08382 (fetched 11:03 PM ET): 66.2% top-1, against 68% for Bertram et al. 2024; 5.12M picks, random 22.1%; "filtering for high-ranked players made no significant difference".
- MTG packs hold up to 14 cards, so these do not compare directly with a 3-card set (random 33%).

## deadlock-api as an outside check

- `/v1/analytics/item-stats` takes `game_mode` (`normal`, `street_brawl`) and `hero_id`, returns `wins, losses, matches, players` per item: win rate when owned, the confounded measure 0.5.7 and 0.5.8 already used, with no "offered and passed".
- `/v1/analytics/item-wpa-stats` has no `game_mode`, so normal mode only.
- Source: `https://api.deadlock-api.com/openapi.json`, 11:03 PM ET.

## The user's own record

- Builds 0.5.5 and later: 177 drafts, followed 146, went against 31 (17.5%, SE 2.9); 10 of the 31 were "re-roll called, he took a card", 6 of them Enhanced.
- The 0.5.16 call misses 31 of the 177, against 28 for 0.5.15.
- Dec 15 match: 9 of 11 followed; the match before: 10 of 11.
- His words (`calls-all-data-review.md:36-41`): "made sense except for draft 1 and draft 8 … spirit burn is a 6.4k vs a 3.2k"; ties should count as a success; "augmented with top player data … should strictly improve it"; "I need to see it in game".

## Re-roll scoring

- Re-roll agreement (`rerollAgreement`, `scripts/train/proof-stats.ts:97`): share of sets with a re-roll left where (call is re-roll) equals (player re-rolled).
- Loop sample: 73.6 to 78.7; never re-rolling scores 79.5. The mod's re-roll rate went 30.3% to 17.0% (players 20.5%); agreement on sets the players re-rolled fell to 39.5%.
- Test: 66.1 to 76.8 (SE 1.3); never re-rolling 78.5.
- `draft-advisors-online.md:38-47`: "never re-rolling agrees 78.6% … agreement cannot judge it"; "re-roll changes are judged on value, not agreement".

## Which measure to use

- Y1 is coarse: the loop's whole change was +0.22 (cluster SE 0.07, 3 SE).
- Mean log-loss of the kept card on the same 45,019 Fit sets moved 0.6862 to 0.6808, a change of 0.0053 (cluster SE 0.0005, 10.7 SE): the same target, about 3 times as sensitive. `loop-score.ts:112` already stores `loss` per set and does not score on it.
- Either-card can be gamed by widening the tie. Calibration exists (`proof-stats.ts:59`).
- Win rate of call-followers: the 2.6-point gap has SE about 0.8 and a call change moves about 1% of sets, so it cannot separate candidates.
- The user's 177 drafts: SE 2.9, a sanity check only.
- Recommended: held-out log-loss as the score with Y1 and calibration as guards, and re-roll judged by expected value against kept outcomes.

## Is imitation a sound target

- Imitation caps the advice at the players' consensus, mistakes included.
- On disk: +0.3 Y1 per doubling of matches; 97.3% of hero-card terms rest on fewer than 30 keeps; Test confirms none of the loop's +0.22.
- Every documented advisor imitates winners, not raw win rate.
- A win-based target needs offered-and-passed comparisons with player and hero fixed effects; at 2,413 matches it detects only multi-point effects.
- A mixed target is buildable: imitate, then shift a hero-card term by its shrunk "won when kept minus won when passed" lift.
- Recommended: keep imitation and add a winner-weighted or lift-shrunk term judged on log-loss.

## Practices that carry over

- Fit on old-window Fit only; choose on match-grouped folds; read frozen, fresh and New Test once each.
- Keep only gains of 2 paired SE or more.
- Ties count as hits; either-card is not the score.
- Re-roll is judged on value, not agreement.
- Calibration within 2 SE; replay the user's 177 drafts.
- Add to the rule system, never replace it (user, Dec 9).
- Ruled out: raw win rate as the target; the 300-set sample as a score (SE 2.6); re-roll agreement as a quality measure; trees, ally-hero and owned-tier inputs (+0 to 0.11, within noise).
