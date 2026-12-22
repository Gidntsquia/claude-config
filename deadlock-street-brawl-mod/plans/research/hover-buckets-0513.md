# Card hover rows into fewer buckets, 0.5.13

Answers: Which lines does a card's hover box show, which model inputs feed each row, how big is each row in real drafts, ways to merge the rows into fewer buckets, what reads the row labels.

Researcher run 2026-12-12 11:33 AM ET, tier repo, one open question. Paths are under `src/draft/` unless given.

## Hover lines under rules 12, in order

`tipLines` (core.ts:705-709), rows from `explained` (core.ts:1154-1179), drawn at main.ts:874-881.

1. `<name>  <sign>` (sign − ~ + ++ +++; core.ts:708).
2. Lead notes when present: `Close call with <card>` (core.ts:931-932), `Better card on a re-roll: N%` (core.ts:1566-1568).
3. `Win rate on <Hero>: +x.x% against the average item, N matches`, or `: average`; left out when the hero has no row (`winLine`, core.ts:1140-1148).
4. `Kept by high-elo players: N%` (core.ts:1171).
5. `Model score: ±x.xx, from the rows below` (core.ts:1172).
6. `<Hero> tier <S|A|B|C|D|->: ±x.xx`, always shown.
7. Each dropped at 0.00: `Enhanced`, `Vs enemy team`, `With your items`, `Build fit`, `Round and cost`, `Other`, followed by ` ±x.xx` (`heroRows`, core.ts:1101-1136; labels :1122-1131).
8. Other notes: `Hover the bonus picture to count the exact item` (core.ts:1473).

An unmatched card shows only `Name not matched to an item` (core.ts:706). With no table the box is `0.5.8 score: …` plus 0.5.8's rows (`unexplained`, core.ts:1181-1197).

## Inputs per row

`draftGroupOf` core.ts:1084-1093, `heroRows` :1101-1121, `HERO_INPUTS` :1029, `cardsOf10` :878-892.

Inputs: 0 win rate on the hero, 1 pick rate, 2 hero kit fit, 3 counter vs enemies, 4 synergy with owned items, 5 item tier, 6 active, 7 upgrade, 8 enhanced, 9 dup, 10 popularity not backed by wins or kit, 11 pair, 12 bonus, 13 Build fit model, 14 enhanced beats another card, 15-34 tier x round, 35-46 tier x re-rolls left, 47 owned items in the same category, 48 tier above the best other card, 49 0.5.8 score above the best other card.

- `<Hero> tier`: heroCard + card intercepts of the plain item + inputs 0, 1, 2, 5, 10 with nothing owned (H).
- `Enhanced`: 8 and 14 from 0, plus the enhanced copy's intercepts minus the plain item's.
- `Vs enemy team`: 3 + enemy pair terms.
- `With your items`: 4 + 47 + owned pair terms.
- `Build fit`: 13.
- `Round and cost`: 15-46 + 48.
- `Other`: 6, 7, 9, 11, 12, 49, minus the centring constant of 8 and 14, plus how far this draft's 0/1/2/5/10 move from H. Weights of 9, 11, 12 are 0.

## The 0.5.12 match log

`/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log`: `SBH start` 0.5.12 (built 2026-12-12 10:49 AM ET), 55 `SBH draft` lines 11:03 to 11:21 AM ET, all Solomon, 165 cards. Not yet copied into `logs/`.

## Three real boxes

From `report/letters-0512/draft-02/05/14.html` (the 0943 log redrawn; the suggested card of each).

Box A, draft 2 (11 lines):

    Tankbuster  ++
    Better card on a re-roll: 7%
    Win rate on Solomon: +1.7% against the average item, 53,702 matches
    Kept by high-elo players: 72%
    Model score: +2.12, from the rows below
    Solomon tier S: +0.84
    Vs enemy team +0.11
    With your items −0.10
    Build fit −0.03
    Round and cost +1.42
    Other −0.12

Box B, draft 5 (12 lines):

    Arcane Surge  +++
    Better card on a re-roll: 52%
    Win rate on Solomon: +0.5% against the average item, 15,030 matches
    Kept by high-elo players: 83%
    Model score: +4.43, from the rows below
    Solomon tier A: +0.05
    Enhanced +2.50
    Vs enemy team −0.02
    With your items +0.04
    Build fit −0.03
    Round and cost +2.02
    Other −0.13

Box C, draft 14 (11 lines):

    Lightning Scroll  ++
    Win rate on Solomon: −2.7% against the average item, 21,630 matches
    Kept by high-elo players: 78%
    Model score: +1.14, from the rows below
    Solomon tier B: −0.40
    Enhanced +3.27
    Vs enemy team +0.10
    With your items +0.18
    Build fit +0.04
    Round and cost −1.91
    Other −0.14

## Row sizes

All 165 cards of the 0.5.12 match log. Spread = max minus min over a draft's 3 cards, which is what decides the pick.

| Row | Shown on | Mean abs | Max abs | Spread mean | Spread max |
|---|---|---|---|---|---|
| Hero tier | 165 | 0.99 | 2.37 | 1.79 | 4.10 |
| Enhanced | 16 | 2.57 | 2.93 | 2.57 | 2.93 |
| With your items | 165 | 0.27 | 1.05 | 0.49 | 1.91 |
| Vs enemy team | 151 | 0.14 | 1.07 | 0.29 | 1.12 |
| Round and cost | 165 | 0.91 | 3.90 | 0.28 | 3.43 |
| Other | 165 | 0.17 | 0.36 | 0.26 | 0.58 |
| Build fit | 165 | 0.09 | 0.23 | 0.22 | 0.35 |

Tier and Enhanced decide the pick, then With your items. Round and cost is large but mostly the same on all three cards (draft 1: +3.90, +3.90, +3.89). Build fit, Other and usually Vs enemy team are small.

## Lines per box

- Match log: min 9, median 11, max 13. Kept, Win rate and Model score on 165 of 165 cards; `Better card on a re-roll` on 120; bonus note on 10; `Close call` on 6.
- Cap of 15: `tipRows` (main.ts:704), cut at main.ts:874, height main.ts:798; tests v0511.test.ts:211, v0512.test.ts:308; scripts/signs-page.ts:51.
- Box width follows the longest line, 300 to 640 px (main.ts:876); the win-rate line is usually the longest.

## What reads the row labels

- `__tests__/v0512.test.ts`: :160 label list, :169-175 and :183-184 input-to-label map, :192-220 exact rows, :295 `heroTier` equals `rows[0]`, :306-321 tip order, :337 `model` sums, :379 and :407 the ` tier ` line, :422-432 `display.letters`.
- `__tests__/v0511.test.ts`: :72-128, :198-242 use `modelRows` (rules 11), untouched if only `heroRows` changes; :199 looks up `'Enhanced'`.
- `scripts/train/yardstick.ts`: :548-558 (`display.rows.mismatches`, `display.enhanced` by `label === 'Enhanced'` at :550, printed :871), :823 `tierRowOff`.
- SBH log, main.ts: :1867 `grades`, :1874 `heroTier`, :1875 `rows`, :1878 `model` (object keyed by row label).
- `scripts/report.ts` compares call, tie and scores only (:294, :363); replays by version (:100-101, :132-140).
- `scripts/letters-page.ts:42`, `scripts/signs-page.ts:51` draw `tipLines`.
- Docs: README.md:44 names all six labels; `../dsbh-wiki/Mod-How-It-Works.md:213-225`; gamebanana texts name no label.

## The sum rule

`heroRows` core.ts:1133-1135: gap = round(u*100) − tier cents − sum of draft rows' cents, placed on the draft row with the largest absolute cents; tier row fixed at round(H*100) (:1122). Merging rows keeps the sum when a merged row's cents are the sum of its members' cents after the gap is placed. The tier row must stay untouched (`heroTier`, `tierRowOff`).

## Ways to bucket

Each sums to the model score to the cent.

1. Two buckets, tier and `This draft`: A `+0.84` / `+1.28`; B `+0.05` / `+4.38`; C `−0.40` / `+1.54`. Hides that Enhanced makes B and C.
2. Three buckets, tier / `This match` (enemies + items + Build fit) / `This card` (Enhanced + Round and cost + Other): A `+0.84` / `−0.02` / `+1.30`; B `+0.05` / `−0.01` / `+4.39`; C `−0.40` / `+0.32` / `+1.22`. In C, Enhanced +3.27 and Round and cost −1.91 cancel in one bucket.
3. Tier and Enhanced kept, every other row under 0.15 folded into `Other`:
   - A: `Solomon tier S: +0.84` / `Round and cost +1.42` / `Other −0.14`
   - B: `Solomon tier A: +0.05` / `Enhanced +2.50` / `Round and cost +2.02` / `Other −0.14`
   - C: `Solomon tier B: −0.40` / `Enhanced +3.27` / `With your items +0.18` / `Round and cost −1.91`
4. Drop non-score lines: Win rate (the widest), Kept % and `Model score` take 3 lines on every card. `Model score` is the only place the number appears.
5. Rows relative to the best other card (new-log draft 1, Extra Spirit against Extra Stamina: tier +0.16, Vs enemy −0.04, Build fit +0.17, total +0.32). Removes the shared Round and cost offset; a new unit.

Researcher's pick: 3 plus dropping the Win rate line, a box of 6 to 8 lines.

## Practices that apply

- Exact cent sum, nothing hidden (score-display-0511.md:180); tier row fixed; gap on the largest draft row.
- One unit, model points.
- At most 15 lines, notes first.
- Gate as rules 13; a 0.5.12 log's `model` keys keep the old labels; `'Enhanced'` must survive or yardstick.ts:550 changes.
- Keep every SBH field; add, do not rename.
- Update README.md:44 and the wiki's Mod-How-It-Works.md:213-225.
- No `!`, em dashes or arrows; minus is U+2212.

## Round and cost terms: what they are and whether they change picks

Researcher run 2026-12-12 11:45 to 11:54 AM ET, one fact. Command: `npx tsx /tmp/claude-1000/s/608410300628/scratchpad/round.mts` (scratch script, not in the repo).

- Inputs 15-34: one-hots for item tier (1-4) x round (1-5). Inputs 35-46: tier x re-rolls left (0, 1, 2+). Input 48: the card's tier minus the highest tier among the other offered cards. Tier-5 cards get only input 48 (`FIT_TIERS` is [1,2,3,4]). src/draft/core.ts:829-834, 853-871, 878-891, 1084-1093.
- "Cost" is only the item's tier, the normal price class. A Street Brawl draft charges no souls and the fit reads no price (plans/research/scoring-0-5-8.md:37; scripts/train/fit059.ts:66-69).
- Tier x round weights (model points), rounds 1 to 5:

  | Tier | R1 | R2 | R3 | R4 | R5 |
  |---|---|---|---|---|---|
  | T1 | +1.59 | +1.74 | +1.56 | +1.02 | +1.61 |
  | T2 | −0.34 | +0.59 | +1.08 | +1.43 | +1.69 |
  | T3 | −0.01 | −0.17 | −0.12 | −0.57 | +1.35 |
  | T4 | +0.27 | +0.10 | −0.47 | −0.75 | −0.53 |

- Tier x re-rolls left (0 / 1 / 2+): T1 +0.94 +1.71 0; T2 +0.73 +0.84 0; T3 −0.64 −0.08 0; T4 −0.83 −0.43 0 (2+ never appears in Fit).
- Input 48: +0.92 per tier above the other cards. Flat tier input 5 (inside the hero tier row): only +0.08 per tier step. Centring constant of 15-46 and 48: +0.59 on every card.
- When all three cards share a tier the row is the same number on each card and cannot change the pick: 7,731 of 12,038 frozen sets, 3,965 of 6,181 fresh sets.
- With inputs 15-46 and 48 set to 0 (no refit) the top card differs in 1,243 of 12,038 frozen sets (10.33%) and 687 of 6,181 fresh sets (11.11%); Y1 falls from 70.34% to 66.99% frozen and from 71.43% to 67.59% fresh. A no-refit test likely overstates what a refit without them would lose.
- By part: only 15-46 at 0: frozen 66.47%, fresh 67.71%. Only 48 at 0: frozen 67.04%, fresh 67.85%.
- Where the top card changes, the higher-tier card usually wins with the terms and loses without (frozen 752 of 1,243, fresh 404 of 687). Example: round 2, 1 re-roll left, Siphon Bullets T4 0.70 beats Superior Cooldown T3 −0.66 with the terms and loses −0.49 to −0.08 without; the player kept Siphon Bullets.
- No earlier research file tested a fit without these inputs (fitted-scorer.md:30 lists them as not probed).
