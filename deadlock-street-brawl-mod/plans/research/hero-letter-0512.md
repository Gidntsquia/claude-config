# Per-hero tier letter on the plate (0.5.12)

Answers: Why does the plate's tier letter disagree with the suggested pick? Where the letter comes from, per-hero letter options, how often each is out-ranked by the pick, cut points, vpk cost, what reads the letter.

Researched 2026-12-12, 09:44 to 09:49 AM ET, by two researchers (tier repo; 5 open questions). Scripts, read-only: `/tmp/claude-1000/s/827287897137/scratchpad/letters.py`, `win.py`, `base.py`, `a.mts` (scratch; may be gone).

## Where the letter comes from today

- `gradesOf` (src/draft/core.ts:647-656) calls `itemTiers` and `rank` in vendor/app/src/brawl/tierlist.ts:95-108 and :60-78 on the all-hero list vendor/app/public/data/analytics/brawl/tier-list.json (packed as `tierItems`/`tierGames`, scripts/slim.ts:247-248; unpacked src/draft/data.ts:104).
- Score = 0.7 z(win rate, 500-match prior) + 0.3 z(log usage), standardised against the items of the same item tier, cut at 1.15 S, 0.35 A, -0.6 B, else C (tierlist.ts:36-40). `-` = item not in the list, `?` = unmatched card (core.ts:1203).
- 172 graded items: S 20, A 44, B 65, C 43.
- The letter is the same for every hero and every draft: main.ts:1840 passes `gradesOf(tierData(data), input.items)`.

## The 0.5.11 match log

- `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log`, 1,779,727 bytes, last written 2026-12-12 09:43 AM ET, `SBH start` version 0.5.11. Not yet copied into `logs/`.
- One Solomon (hero 85) match, 14 drafts 09:27 to 09:35 AM ET, 12 take calls, 2 re-roll calls, 12 `SBH pick` lines.
- 4 of 12 take calls went to a lower general letter (letter, sign, model score):
  - Draft 2: Healbane S ++ 1.09, Tankbuster A ++ 2.12, Slowing Bullets C ~ -1.27. Call Tankbuster (picked).
  - Draft 4: Hunter's Aura B − -2.20, Superior Duration S ~ -0.66, Superior Cooldown A ++ 1.06. Call Superior Cooldown (picked).
  - Draft 5: Arcane Surge enhanced A +++ 4.43, Mystic Vulnerability S +++ 2.57, Enduring Speed A ++ 1.43. Call Arcane Surge (picked).
  - Draft 14: Escalating Exposure S ~ -1.46, Lightning Scroll enhanced B ++ 1.14, Unstable Concoction C ~ -0.40. Call Lightning Scroll; user picked Unstable Concoction.
- With the app's `rank` run on Solomon's own item rows, drafts 2 and 4 stop disagreeing; 5 and 14 still do, and in both the card taken is enhanced.

## Per-hero values the mod already ships

- `stats[hero].is`: item_stats rows (wins, matches) per hero (slim.ts:236), behind `winTable` and the hover win-rate line. 7,509 of 44 x 173 = 7,612 cells have a row; 103 none; 60 under 500 matches; 0 under 100. All players, not high-elo.
- data/fit-0510.json `table.hero` (heroCard intercepts, key `<hero>|<id>:<0|1>`, 11,157 entries) and `table.card` (`<id>:<0|1>`): the hover row `High-elo picks on <Hero>`. Hero, item and enhanced flag only.
- Inputs that are constant inside a hero x card cell (max spread 0.000 over Fit, Test and fresh): 0 winLift (w .3892), 1 pop (.5825), 2 kit (.0657), 5 tier (.0586), 10 unbacked (-.0091). Each enters M as w*(x-mean)/sd. They are 0.5.8's `nums` for a plain card with nothing owned (`movesOf(input,id,[])`).
- Everything else in M depends on the draft: counter, enemy pair terms, synergy, upgrade, dup, pair, fit, owned pair terms, tier by round and re-rolls, tier above, score above, enhanced, beats, bonus. Input 6 (active) was not checked.

## Hero-item part of the model (H)

H = heroCard[`<hero>|<id>:0`] + card[`<id>:0`] + the terms of inputs 0, 1, 2, 5, 10 for a plain card with nothing owned.

- 11,847 hero x card cells over 44 heroes. Percentiles 10/25/50/75/90: -1.33 / -0.85 / -0.33 / 0.38 / 1.08; minus each hero's median: -0.99 / -0.52 / 0 / 0.69 / 1.41.
- Thin data: 690 cells never offered in Fit, 7,881 under 10 Fit offers; the fit's L2 penalty of 8 shrinks those intercepts toward 0, so a thin cell falls back on the hero-free card strength and the five inputs.
- Computable at draft time from shipped data (`unpackFit` and the engine's parts), or shipped as 4 cut values per hero (44 x 4 numbers).

## How often the pick is out-ranked by another card's letter

Letters cut within each hero's pool at S top 10%, A next 20%, B next 40%, C next 20%, D bottom 10%. Share of sets where the suggested card (highest M) does not hold the best letter of the three; frozen Test (12,038 sets) / fresh (6,181); in brackets, 2 or more letters below.

| Letter from | frozen | fresh |
| --- | --- | --- |
| general S/A/B/C as shipped | 34.9% (11.5) | 33.9% (11.8) |
| intercepts only | 31.6% | 32.4% |
| win rate on the hero | 25.8% (7.7) | 26.1% (8.1) |
| H (intercepts plus hero-item inputs) | 11.2% (2.3) | 11.1% (2.2) |
| high-elo kept share, shrunk k=20 | 5.3% (0.2) | 5.4% (0.3) |
| full model score M | 0 | 0 |

Cutting within hero and item tier instead of within hero: H 13.7 / 13.3, kept share 8.0 / 8.1.

## Options for a per-hero letter

- Full M: never "A over S", but the same item changes letter between drafts and the letter repeats the sign.
- H: stable per hero, in the model's units, backed by the high-elo fit with shrinkage; out-ranked in about 11% of sets.
- Win rate: out-ranked in about 26%; item win rates inside a hero-tier group spread only about 1.7 points.
- Kept share: about 5%, but most cells rest on fewer than 10 offers.
- Within the hero's pool beats within hero and tier, because sets mix tiers. A fixed cross-hero scale would hand some heroes no S.
- Researcher's recommendation: H, percentile cuts within the hero, M kept for the pick and the sign; when letter and pick disagree the hover names the draft reason.

## How public tier lists set cut points

- LoLalytics names inputs, gives no cuts (https://lolalytics.com/lol/tierlist/).
- Smogon quantitative tiering: mean-rank stretches or Ward clustering (https://www.smogon.com/forums/threads/quantitative-tiering-in-viability-rankings.3649801/post-8116650).
- Deadlock Labs: bands relative to average win rate (page returned 403; search summary only).
- The app's own tierlist.ts: z cuts 1.15 / 0.35 / -0.6 (about 13% S, 25% A, 35% B, rest C).
- Common practice: relative bands on a composite score. Percentile or z cuts within the hero give every hero the same letter mix.

## What reads the letter

- src/draft/main.ts:823, :846 `setText(ui.tier[i], p.grade)`, :1864 `grades:` field of `SBH draft`.
- src/draft/core.ts:553 (Plate.grade), :647-656, :1179/:1191/:1203.
- scripts/train/port.ts:138; scripts/report.ts:90, :138; scripts/signs-page.ts:18; scripts/pictures.ts:172, :220, :262; scripts/gif.ts:66, :97.
- Tests: src/draft/__tests__/v0511.test.ts:184-185 (grade equals rules 10's), :195 (no digit); `gradesOf` calls in v05, v059, v0510 and approach tests.
- data/yardstick.json `display` holds sign tallies only, no letter.
- README.md:35, :63; gamebanana/description.html:4, description.txt:5; ../dsbh-wiki/Mod-How-It-Works.md:34, :152; ../dsbh-wiki/Tier-List.md:38 ("The grades above are the same in the app and in the mod").

## vpk room

- 7,531,670 of 7,557,186 bytes, 25,516 free.
- One letter per cell as a JSON string per hero: about 7.9 KB; 2 bits per cell base64: about 2.5 KB; computed at load from shipped data: about 0 data bytes.
- Unverified: whether the vpk stores the script compressed (`grep -n -i compress scripts/build.ts`: no hit).

## Practices that apply

- Gate the display change by rules number (rules 12), else report.ts replays of 0.5.11 logs read not-same.
- Keep the `grades` field of `SBH draft` and add a new field; every SBH line stays.
- No digit on the plate (imbue cell excepted); hover box at most 15 lines, notes first.
- No `!`, em dashes, arrows or middle dots; minus is U+2212.
- Anchor at the hero's median item; keep the fit's shrinkage; no refit if picks must stay.
- Say what changed: the wiki's Tier-List.md:38 claim must change.
