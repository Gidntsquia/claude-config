# Calls in the 0.5.15 match of Dec 15 and ways to improve them

Answers: Which calls did the user go against in his newest 0.5.15 match, which score term decided each, where is the live console.log, what kinds of call are doubtful, which ways to improve the calls exist and what each could gain, which earlier practices still apply.

Researched 2026-12-15, about 2:25 PM ET, at 828fb96.

## The logs

- Live log: `/mnt/d/SteamLibrary/steamapps/common/Deadlock/game/citadel/console.log` (`GAME` in `scripts/lib.ts:10`, on /mnt/d), 1,074,306 bytes, last written 2026-12-15 2:00 PM ET, 480 SBH lines. `SBH start` says 0.5.15, built 2026-12-14 23:48 ET. It is not yet copied into `logs/`.
- It holds one Solomon (hero 85) match, drafts 1:52 to 1:56 PM ET on Dec 15, enemies 3/19/2/16.
- Installed `addons/pak06_dir.vpk`: 7,519,998 bytes, dated 2026-12-15 1:48 PM ET.
- The two before it: `logs/console-2026-12-12-2347.log` (0.5.14, Solomon, 11 drafts) and `logs/console-2026-12-12-2033.log` (0.5.13, 18 drafts).
- No SBH error, unknown-hero or fallback line in the newest log; every draft has a fitted table; pips always `missing:[]`. Two oddities: the pre-draft `SBH state` at 13:51:58 read the re-rolls text before the game filled it; the D11 bonus name was read 0.3 s after the call.

## Per-draft table

Dec 15 match, 0.5.15, Solomon, 3 rounds, 11 drafts (9 picks, 2 re-rolls). Letters are general/hero.

| Draft | Cards and scores | Call | Kept | Followed |
| --- | --- | --- | --- | --- |
| D1 (R1 C1) | Opening Rounds 1.18 B/A; Enchanter's Emblem (Enhanced) 3.08 S/S; Spirit Strike 1.26 C/B | take Enchanter's Emblem | Enchanter's Emblem | yes |
| D2 (R1 C2) | Return Fire 0.14; Mystic Vulnerability 1.52 S/A; Slowing Bullets -0.31 | take Mystic Vulnerability | Mystic Vulnerability | yes |
| D3 (R1 C3) | Berserker -2.01 B/D; Greater Expansion 1.44 S/S; Tankbuster 1.70 A/S | take Tankbuster | Greater Expansion | no |
| D4 (R2 C1) | Suppressor 1.97; Improved Spirit 3.30 A/S; Enduring Speed 1.50 | take Improved Spirit | Improved Spirit | yes |
| D5 (R2 C2) | Cultist Sacrifice -2.19; Knockdown 1.64 B/B; Point Blank -2.16 | re-roll (gain 0.50, chance 0.92) | re-rolled | yes |
| D6 (R2 C2) | Ballistic Enchantment -1.08; Superior Cooldown 1.33 A/S; Sharpshooter -1.92 | take Superior Cooldown | Superior Cooldown | yes |
| D7 (R2 C3) | Crippling Headshot -2.93 A/C; Lucky Shot -2.68 B/C; Counterspell -1.38 B/A | take Counterspell | Crippling Headshot | no |
| D8 (R3 C1) | Long Range 1.27; Guardian Ward 2.75 A/A; Mystic Slow 3.29 A/S | take Mystic Slow | Mystic Slow | yes |
| D9 (R3 C2) | Fortitude -0.50; Headhunter -1.16; Hunter's Aura -1.69 | re-roll (gain 0.30, chance 0.80) | re-rolled | yes |
| D10 (R3 C2) | Tankbuster 1.77 A/S; Warp Stone -1.15; Counterspell -0.76 | take Tankbuster | Tankbuster | yes |
| D11 (R3 C3) | Vortex Web (Enhanced) 1.31 C/B; Cursed Relic -2.10; Transcendent Cooldown 0.58 A/A | take Vortex Web | Vortex Web | yes |

9 followed, 2 not (D3, D7). No tie was called.

Previous match (0.5.14, Solomon, 11 drafts): 10 followed; D11 (Lightning Scroll -0.38 / Focus Lens -1.31 / Glass Cannon -4.14) the call was re-roll and he kept Lightning Scroll.

## Which term decided each doubtful draft

Re-roll calls come only from the rule (`rankCall`, `src/draft/fitted.ts:86-89`); the fitted model only reorders take calls.

- D3 (against the call): the rule ranked Greater Expansion first (3.11 against 2.83); the fitted model flipped it. Tankbuster gains +0.52 from the owned-item pair with Enchanter's Emblem; Greater Expansion loses -0.44 from two enemy-hero pairs and -0.17 counter. Base terms are nearly equal.
- D7 (against the call): all three negative. Counterspell is a lower item tier, so it avoids the tier-by-round term; Crippling Headshot loses -0.64 on the owned pair with Greater Expansion. The user took the higher-tier card.
- D11 (followed, doubtful): the rule ranked Transcendent Cooldown first (2.67 against 2.26); Vortex Web (Enhanced) won on Extra +2.73 alone, with Base -1.81 and general letter C. The rival's bonus picture was read after the call and its Extra stayed 0.00.
- D1 (followed, box contradicts call): re-roll box shows expected 3.21 against best 3.08, but the rule's pool gain is -0.65, so the call is take.
- D10 (followed): Tankbuster won on owned-item pairs, Context +1.18; the same card had +0.48 in D3.

## Kinds of doubtful call

1. Fitted pair terms (enemy hero, owned item) of 0.2 to 0.5 override the rule's order between cards with equal base terms (D3, D10). The user sided with the rule's card.
2. A lower-tier card beats a higher-tier card when all three are negative (D7; 0.5.11 draft 14 was the same kind).
3. An Enhanced card wins on the enhanced term alone with a weak base (D11; the 0.5.11 D14 Enhanced call was ignored).
4. The re-roll call is made on the rule's scale, not the model's, so the box and the call can disagree (D1; old match D11).

Sample: 2 of 11 not followed in the newest match, 1 of 12 in the one before. Too few to rank the kinds.

## Ways to improve

Against 0.5.14: frozen Y1 70.34 (SE 0.42), fresh 71.43 (SE 0.62). Ceiling for a player-independent Y1 is near 75 to 80%.

| Way | Tried | Likely gain |
| --- | --- | --- |
| Fresher replays (after Dec 10) and a refit | learning curve: about 0.3 points per doubling | +0.3 to 0.6 |
| LightGBM trees | 0.5.10: fresh 71.41 against the logit's 71.43 | about 0 |
| New inputs (ally heroes, enemy items, round terms) | no; replays hold them | +0.5 to 1.5, unproven |
| Stronger shrinkage on pair terms | no; answers kind 1 | small |
| Re-roll call on the model's scale | no; the yardstick cannot score it | not measurable by Y1 |
| Fixing rule rows | matters only for re-roll calls and the fallback | small |

Recommended by the researcher: a refit on a fresher window plus context inputs and pair-term shrinkage, judged on `yardstick:full`.

## Numbers on file

- `data/yardstick.json`: frozen Y1 70.34, either-card 73.94, 12,038 sets / 368 matches; fresh Y1 71.43, either-card 74.99, 6,181 sets / 156 matches.
- `npm run yardstick` now: Y1 72.7% (SE 2.6), either card 74.7%, 0 changed calls, 18.9 s.
- `build/train/drafts.jsonl.gz`: 1,844 matches, 127,809 sets, Nov 29 to Dec 6. `drafts-fresh.jsonl.gz`: 156 matches, 11,154 sets, Dec 7 to Dec 10.
- Fitted tables: `data/fit-0510.json` last committed 2026-12-12, fitted on Nov 29 to Dec 7 matches. Rule data window Nov 25 to Dec 5, after the 2026-11-26 patch.
- Unverified: whether a balance patch came out after 2026-11-26 (WebSearch found none; Steam news not checked).
- vpk room: about 37 kB under the 7,557,186 cap.

## Practices that still apply

- Y1 with ties counted as hits; frozen and fresh reported separately with a 2 SE bar.
- `npm run yardstick` for every change, `yardstick:full` for a release; `npm run golden -- --diff` after any change under `src/draft/` (an intended call change differs from `build/golden-0514.json` and is explained).
- Never fit on Test matches (first Test match 149643942).
- Add to the rule system with high-elo data, never replace it (user, Dec 9).
- Check the user's own logs draft by draft; he judges by whether calls "made sense".

Out of date: line refs to `src/draft/core.ts`; old vpk room figures; the "65 to 70% ceiling"; pick-share approaches; "lightgbm not installed".
