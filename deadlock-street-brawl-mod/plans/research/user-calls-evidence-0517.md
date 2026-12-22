# What the data on disk says about the user's three calls, and every call he has named (0.5.17)

Answers: do high-elo replays and round data back the user on Infernus Rapid Recharge and Kelvin Rapid Recharge, Superior Cooldown and Toxic Bullets, how often players re-roll such sets, which calls the user has named right or wrong, how to check a changed call against his judgement.

Researcher pass of 2026-12-16, 9:09 to 9:16 AM ET. Scratch scripts: `/tmp/claude-1000/s/975846445388/scratchpad/group-c/` (`main.mts`, `logs.mts`, `enh.mts`).

## The three sets

- Example 3 is the user's own draft (draft 10, Dec 8, 7:11:42 PM ET, `logs/console-2026-12-08-2005.log`): Infernus, round 3, choice 2, 1 re-roll left; Rapid Recharge Enhanced 1.51, Stamina Mastery 0.62, Toxic Bullets Enhanced 1.13. 0.5.17 calls re-roll (best 1.507, expected 1.636). He took Enhanced Rapid Recharge, which was also the call of the build he played then.
- Example 7: replay set, match 154184716, Kelvin, round 2, choice 2, 1 re-roll left, three plain tier-3 cards: Express Shot 0.85, Superior Cooldown 1.31, Rapid Recharge 1.40. 0.5.17 calls re-roll. The player kept Superior Cooldown.
- Example 9: replay set, match 153752259, Kelvin, round 4, choice 2, 1 re-roll left, three plain tier-3 cards: Spirit Snatch 0.22, Healing Nova 0.55, Toxic Bullets 0.55. 0.5.17 takes Toxic Bullets, close with Healing Nova. The player kept Healing Nova and did not re-roll.

## What high-elo players did with these cards

104,193 qualifying sets from 2,413 matches across the three drafts files.

| Hero, card | Offered | Kept | Re-rolled past |
| --- | --- | --- | --- |
| Infernus, Rapid Recharge Enhanced | 11 | 10 | 1 |
| Infernus, Rapid Recharge plain | 315 | 116 (36.8%, SE 2.7) | 23 (7.3%) |
| Kelvin, Rapid Recharge Enhanced | 7 | 6 | 0 |
| Kelvin, Rapid Recharge plain | 71 | 35 (49.3%, SE 5.9) | 5 (7.0%) |
| Kelvin, Superior Cooldown Enhanced | 5 | 5 | 0 |
| Kelvin, Superior Cooldown plain | 63 | 37 (58.7%, SE 6.2) | 4 |
| Kelvin, Toxic Bullets Enhanced | 1 | 0 | 0 |
| Kelvin, Toxic Bullets plain | 28 | 1 (3.6%) | 5 (17.9%) |

These counts come from the replay drafts, about 10% of whose sets carry a phantom low card (`replay-low-card-0517.md`); the cards above are tier 3 and not among the phantom kinds.

## Raw round-win difference, owning against not (same hero, same round)

`build/train/rounds/matches.jsonl.gz`, 982,492 matches; no rank field, so no high-rank split. SE unclustered. Raw rates are confounded by player skill and build.

- Infernus Rapid Recharge: Enhanced +1.24 pts (SE 0.26); plain -0.18 (0.12).
- Kelvin Rapid Recharge: Enhanced +2.66 (0.41); plain +0.63 (0.21).
- Kelvin Superior Cooldown: Enhanced +0.51 (0.46); plain -0.14 (0.20).
- Kelvin Toxic Bullets: plain -2.59 (0.67), about 5,600 owned rounds; Enhanced -4.96 (1.41).

## How often players re-roll sets like example 9

- Kelvin, round 4, re-roll left: 40 of 154 (26.0%, SE 3.5). With three plain tier-3 cards: 5 of 26 (19.2%). Offered Toxic Bullets: 2 of 9.
- All heroes, round 4, plain 3-3-3 set: 565 of 4,306 (13.1%, SE 0.5); round 4 with a re-roll left: 20.2% (SE 0.3).
- By the set's best win value, players re-roll about 19 to 25% in every band. 0.5.17 calls re-roll on 96.8% of sets below 0.4, 63.7% at 0.4 to 0.6, 30.1% at 0.6 to 0.8, 12.3% at 0.8 or more (18,402 round-4 sets).
- Round-2 Kelvin sets with Rapid Recharge or Superior Cooldown: players re-rolled 5 of 60 (8.3%, SE 3.6).

## Every call the user has named

Five, four with the call he wanted:

- (a) Dec 9, 0.5.8, Solomon, draft 1: round 1, choice 1, 1 re-roll; Extra Spirit / Mystic Expansion / Mystic Burst. "made sense except for draft 1 and draft 8". No wanted card stated; he took Mystic Expansion. 0.5.17 calls Extra Spirit.
- (b) Dec 9, Solomon, draft 8: round 2, choice 3, 0 re-rolls; Spirit Snatch / Greater Expansion / Spirit Burn. "I'm not sure why Greater expansion was valued over spirit burn when spirit burn is a 6.4k vs a 3.2k and its one of the strongest items in the game in general". 0.5.17: take Spirit Burn (2.08 against 1.67), as he said.
- (c) Dec 16, Infernus, example 3: "Infernus should take enhanced rapid recharge". 0.5.17: re-roll.
- (d) Dec 16, Kelvin, example 7: "Kelvin should take either rapid recharge or superior cooldown on example 7". 0.5.17: re-roll.
- (e) Dec 16, Kelvin, example 9: "Kelvin should reroll on example 9". 0.5.17: Toxic Bullets.

0.5.17 gets 1 of the 4 with a stated call. The 31 drafts in `calls-0515-match.md` and `calls-all-data-review.md` where he did not follow the call are his actions, not his words. Sources: `plans/EVAL.md`, `plans/archive/EVAL-2026-12-09-street-brawl-helper-0-5-8.md`, `logs/console-2026-12-09-1357.log`.

No committed test or data file holds his named calls as cases (`grep -rln -i -E "user said|named call|user-named|kelvin|infernus" src/draft/core/__tests__/ data/` matched only `data/ability-orders.json` and `data/old-log-calls.json`).

## Outside pages

- Metabot, Kelvin, "Dec 11 Patch", 7 days, mode not stated: Rapid Recharge 50.3% win, 37.8% pick, 31,069 games; Superior Cooldown 51.5%, 33.1%, 27,161; Healing Nova 50.8%, 2.9% pick; Toxic Bullets not listed. https://metabot.gg/en/deadlock/hero/12/builds
- Metabot, Infernus, Dec 11 Patch (version 6913): Rapid Recharge 50.8% win, 41.1% pick, 128,145 games, Core; Toxic Bullets 49.5%, 82.9% pick, 258,431, Core. https://metabot.gg/en/deadlock/hero/1/builds
- Unverified: Mobalytics item stats (`WebFetch https://mobalytics.gg/deadlock/build-stats-kelvin` and `-infernus` returned HTTP 403).
- Unverified: whether the "Dec 11 Patch" changed these items; no call made, budget. It matters because Held-out starts Dec 11.

## Answer A: does the data side with the user

- Example 3: with the user. Players kept Enhanced Rapid Recharge 10 of 11 times; owners won +1.24 pts more rounds.
- Example 7: with the user. Players re-rolled 8.3% of such sets; the player kept Superior Cooldown; 0.5.17's own top card is Rapid Recharge.
- Example 9: clearly against Toxic Bullets (kept 1 of 28; owners -2.6 pts). On re-rolling, with neither: players re-roll such sets 13 to 26% of the time and this player kept Healing Nova.

Researcher's recommendation: change the re-roll threshold and how Enhanced is weighted, not single item terms: both re-roll misses come from a set mean (1.61, 1.64) a small margin above the best card, while players almost never re-roll a set with a card they rate.

## Answer B: checking a changed call against his judgement

1. A committed file of his named calls run as a test (4 cases today, grows each eval). Cheap and exact; small; risks fitting to one draft each.
2. A fresh example page per hero, drawn by `boxes-page.ts` with the shipped call; it is what he judges by.
3. Agreement with high-elo kept cards and re-roll agreement, reported beside the win model.
4. A count of calls that flip on his logged drafts and the replay sets.

Researcher's recommendation: (1) as a test, (2) and (4) as reported pages, (3) reported and never blocking.

## Answer C: earlier practices

- Still apply: replay his logged drafts and list each flip; `golden --diff` after any change under `src/draft/`; never fit on Test; re-roll agreement on 1,000 sets as a guard; the Enhanced lesson (Enhanced was under-called before: predicted 75.9 against kept 79.1; the 0.6.0 regression skipped Enhanced cards), so a sweep of Enhanced cards against the top plain card of the same tier over all heroes fits the example 3 complaint.
- No longer apply: Y1 as a ship target; the 76.9 ceiling; the fitted pair terms and the rule-only re-roll; pick-share measures. "Add to the rule system, never replace it" (Dec 9) conflicts with the round-win call that replaced the rule.
