# Why the yardstick reads as it does (research of 2026-12-09, 19:11 to 19:35 ET)

All numbers are read-only reruns on `build/train/drafts.jsonl.gz` (500 matches; Fit = older 350, Test = newer 150, 5,835 scored Test sets). Scripts: `/tmp/claude-1000/s/342126536713/scratchpad/an.py`, `ex-b.py`, `q2.py`, `c.py` (scratchpad, may be cleared).

## Why pick share scored below 0.5.8

- Pick share (`sharesOf`, `shareOf`, `shareFirst` in `scripts/train/yardstick.ts`, lines 190-232) keys only on hero and item id, and uses the hero's own count only when the card has 30 or more offers on that hero; otherwise it uses the all-heroes rate.
- Fit has 6,063 hero and card cells, median 4 offers; 107 reach 30. In 99.2% of Test sets at least one card falls back to the all-heroes rate, so pick share mostly ignores the hero.
- Example: on Fit, Abrams took Torment Pulse 12 of 22 (all heroes 27%, 149 of 545) and Dispel Magic 1 of 6 (all heroes 34%, 170 of 493); pick share put Dispel Magic first and the player kept Torment Pulse. Abrams and Spirit Burn (1 of 11, all heroes 55%) and Venator and Boundless Spirit (0 of 1, all heroes 60%) fail the same way.
- It counts enhanced and plain copies as one card. Fortitude on Fit: enhanced kept 36 of 41 (88%), plain 143 of 532 (27%); 0.5.8 scores them 3.03 and 2.29 on average. Radiant Regeneration (88% vs 34%) and Mystic Reverb (94% vs 42%) look the same. On the 1,096 Test sets with an enhanced card, 0.5.8 scores 65.6% and pick share 51.8%.
- 0.5.8's rates rest on 4,454,139 hero-matches over 30 days, a median of about 97,000 per hero (`vendor/app/public/data/analytics/brawl/*.json`); Fit has a median of 278 kept-known sets per hero.
- Fixes, Y1 on Test: enhanced copies kept apart 60.6%; the hero's own record blended with the all-heroes rate counted as 10 extra offers, `(takes + 10 x pooled rate) / (offers + 10)`, 61.0%; both 65.4%.
- 0.5.8 right and pick share wrong: 1,275 sets (the blend fixes 479, the enhanced split 214, only both 31, other 551). The reverse: 1,053 sets.
- Timer-closed sets (430 of 5,835, 7.4%; the report's 7.8% is over all sets) score about the same (0.5.8 58.4, pick share 56.3). Rerolled sets never reach Y1 (their kept card is null).

## Why players offered the same cards keep different ones (the ceiling)

- The 61.2% figure is pair agreement: 335 sets (232 Fit, 103 Test) are 166 pairs and one triple with the same hero and the same three item ids, enhanced flags ignored. 0.5.8 scores 57.3% on the 103 Test ones.
- 65 of 169 pairs disagree: 29 in different rounds, 11 with the enhanced flag differing, 14 with a kept card in doubt, 11 with different owned items (counted under the first cause that applies). Example: Bebop round 5 offered Juggernaut enhanced kept it; Bebop round 4 offered plain Juggernaut kept Mystic Reverb.
- Pair agreement is not the ceiling: with one favourite and the rest split evenly, agreement p^2 + (1-p)^2/2 = 0.615 gives p of about 0.77; the pairs' range (54% to 69%) puts the favourite's share at about 70% to 82%. The realistic Y1 ceiling is about 70% to 80%. The earlier "65 to 70%" read pair agreement as the ceiling and was wrong.

## How often the kept card is read wrong

- `keptOf` (`scripts/train/drafts.ts:211`) takes the option found in the player's whole-match item list, null with none or two or more; no time check. Items carry `game_time_s` and `sold_time_s` (`scripts/train/drafts-fetch.ts:220`).
- 3.9% of kept cards were bought more than 10 s after their set closed, 0.3% before it opened; 394 were sold later. A card offered in two of a player's sets is credited to both (1,976 of 19,954 sets).
- 0.5.8 scores 59.7% on the 5,136 Test sets with a clean label and 60.5% on the other 699, so label errors do not hold Y1 down.
- A purchase-time tie-break (the one option bought within 10 s of its set's close) changes no known kept card and labels 1,808 of the 2,084 sets now unknown because two or more options are held, about 9% more labelled sets.

## Scorers measured read-only (Fit to Test)

- random 34.9%, 0.5.8 59.8%, pick share 56.0%, pick share with both fixes 65.4%, conditional-logit choice model (hero x card, card, card x enhanced, card x round, slot, card x owned item) 63.3%, 0.5.8 plus that model 64.8% (weight 1), 0.5.8 plus blended pick share 63.4% (weight 4).
- The choice model's learning curve: 87 matches 60.4%, 175 61.5%, 350 63.3%, about 2 points per doubling.
- The two scorers name the same first card in 53.0% of Test sets (both 71.5% there); where they differ, 0.5.8 46.5%, pick share 38.4%.

## Phone screens format

- Source of truth: `docs/report-style.md` in the config repo (`/home/jaxon/files/claude-config`), lines 7-54; renderer `local-tools/common/md2screens.py` (390 x 844 css px per screen, line 21) and `phone-shot.sh <out-base> screens <file.md>`; `md2screens.py --check <file.md>` prints `screens: <n>` or `not screens: <why>`. Both are linked in `~/.claude/local-tools`.
- Input: `# <label> — <date> — <title>`, each `##` heading starts a screen whose first line is `**Answer:**` and one plain sentence; then full sentences only, no "Label: value" lines, no tables, plain names, ids and sources in HTML comments, times in ET.
- The rejected pictures were REPORT.md sections cut by `phone-shot.sh`'s `md` kind.

## Audit of the last build against its plan (19:43 to 19:45 ET)

- Caches: `build/train/drafts/demo/<match>.json.gz` (546 files) hold each match's raw demo rows; `items.json.gz` holds every player's items as [game_time_s, item_id, sold_time_s, upgrade bits]; also `window.json.gz`, `herostats.json.gz`, `ranks.json`. There is no offline command: `npm run drafts:fetch` rebuilds the drafts file through `readMatch` (`scripts/train/drafts.ts:286`) and sends nothing only when every cache is complete (`drafts-fetch.ts:202-235, 368-370`).
- Owned items at a set (`yardstick.ts:65-75, 146-156`): draftable items bought before the set's first tick plus a per-match offset (the median of kept card purchase time minus set last tick) plus 1 s. Never the kept card; holds a card kept in a later set in 16 of 5,835 Test sets.
- Hero and enemies come from the matched metadata player (`yardstick.ts:142`), right on match 147389833 by hand, as long as the pawn match is right.
- Pawn match (`drafts.ts:188-208`): count of a pawn's option ids found anywhere in a player's items, greedy, ties by index, no time check. Of 3,998 pawns: 134 tied, 37 not given their best player, 17 under 3 ids; 2 players got no pawn.
- Round and choice: choice = 4 - rr (`yardstick.ts:162`), while rr 3 is a set of zero ids in nearly every round, so either choice 1 or the last choice is missing from every round. Round 1 appears for 795 of 3,121 qualifying players; rounds open anywhere from minute 1 to minute 7; the 75 s shift rule (`yardstick.ts:24-27, 138`) fired in 6 matches.
- By requirement: R4 met; R5 differs (no time check, a card credited to two sets, ties by index); R6 never fires (0 sets unknown); R7 assumes 64 ticks/s while the report fits 65.98; R9, R11, R12 (pooling included), R13, R15 met; R10 differs (offset estimate, round and choice possibly shifted). Built with no requirement: the round shift, the shared-close count, the tick-rate slope, the card-seen table.
- Report text that does not match the code: "Kept card known 74.4%" means an option found anywhere in the match's items; the drafts 1 and 8 column headed "on this hero" holds the all-heroes rate; the time-to-pick table's "choices 2 and 3" labelling is unproven.
- Faults by how much they move Y1: choice labelling, kept card with no time check, round numbering, owned items from the offset, pawn ties.

## Round, choice and game time (19:47 ET)

- Ticks to game time: game_time_s = tick / 64 + the match's offset; the per-match median offset is 29.6 s, range 29.28 to 29.89 s over all matches; players within a match differ by a median 0.53 s (90th percentile 1.95 s). The demo schema has no tick-rate column.
- Choice: the user's logs show 4 or 5 rounds per match and choices 1, 2 and 3 in every round. Of 13,705 draftable purchases near a replay round that match none of its visible options, 46.8% come before its first visible set, 6.0% after its last, 47.2% between its sets. So the rr 3 set of zero ids is a hidden choice 1, and choice = 4 - rr holds.
- Round: a player's draftable purchases split into clusters at gaps over 25 s give a round number for every replay round, including the rounds the replay leaves out; the first cluster lies at 10 to 27 s (10th to 90th percentile, median 13 s). 1,174 of 10,772 replay rounds (10.9%) get a different number than the replay's cluster order.
- 23,605 of 42,439 draftable purchases by qualifying players (55.6%) have no set closing in the 15 s before them (hidden choice 1 sets or the shop).
