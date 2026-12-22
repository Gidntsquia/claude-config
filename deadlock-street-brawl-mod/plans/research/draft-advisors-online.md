# How other draft advisors and papers make and prove pick recommendations

Answers: How do 17Lands, Firestone, Draftsmith and Dota Plus compute pick advice, what do draft-pick papers reach and need, imitate good players or optimise win rate, what Street Brawl data is public, Deadlock patch dates, how to show close calls, re-roll as expected value, how to prove calls improved.

Researched 2026-12-15, about 2:55 PM ET. Sources marked opinion or measurement.

## Existing advisors

- Firestone (Hearthstone arena, open source, `libs/arena/common/src/lib/services/arena-card-stats.service.ts`): shows per card the win rate when drawn, win rate in deck, overall pick rate, and pick rate in runs with 6 or more wins; `pickRateImpact` is the high-wins pick rate minus the overall pick rate. Drawn stats need 200 or more draws. Imitation of winners beside win rate; no single learned model.
- 17Lands (third-party write-ups, opinion): GIH WR is the win rate of games with the card in hand; IWD is that minus the win rate when not drawn. Stated biases: GIH WR favours long-game cards, IWD "can be pretty volatile"; treat the data "as a nudge". Unverified: the official metric page (rendered by script).
- Untapped Draftsmith: rates cards 1 to 55, shifting with cards already picked; no accuracy published (vendor text).
- Dota Plus: suggestions from "millions of recent games at each skill bracket", by line-ups, lane and abilities; three build paths; no win-rate weighting or accuracy named.

## Published work

- Ward et al., arXiv 2009.00655 (2020 to 2021): 107,949 human drafts; target the human's pick; top-1 accuracy neural net 48.67%, expert heuristic 44.54%, Naive Bayes 43.35%; humans disagree mid-pack, so 100% is out of reach. Split by draft.
- danieljbrooks/statistical-drafting: a network trained on 17Lands human drafts, winners' picks; no accuracy given.
- DraftRec (WWW 2022): 280,000 LoL and 50,000 Dota 2 matches; player history plus match network; figures not verified.
- Unverified: "The Art of Drafting", JueWuDraft, Hearthstone arena models.

## Imitation against win rate

- Win rate when picked is confounded (TU Delft theses on Dota 2 hero win rates, small-scope measurements).
- The blends in use both imitate winners (Firestone's high-wins pick rate, Brooks's winners' picks); neither switches the target to raw win rate.
- deadlock-api `/v1/analytics/item-wpa-stats` (experimental): win probability added per item; no `game_mode` parameter, so probably normal mode only.

## Deadlock and Street Brawl data

- deadlock-api `/v1/analytics/item-stats` takes `game_mode` (`street_brawl`), hero, `enemy_hero_ids`, badge and time filters.
- No public Street Brawl card advisor was found; tracklock.gg ranks heroes only.
- Patches after 2026-11-26 (Steam news API): Minor Updates on 11-27, 11-29 (base gun damage +4% for most heroes, base health +25) and 11-30 (Mid-Boss, Unstable Rift); nothing gameplay-related since. The fit window (Nov 29 to Dec 7) and the rule data window (Nov 25 to Dec 5) both span patches. Unverified: the holiday update's full notes (HTTP 403).

## Showing uncertain calls

- No advisor documents tie handling; Firestone shows several numbers, Dota Plus three paths.
- Zhang, Liao, Bellamy (FAT* 2020, measurement): shown confidence helps people judge when to trust a model, but does not by itself improve joint decisions.

## Re-roll as expected value

Practitioner mulligan analysis compares the current hand's value with the expected value of the redraw. No peer-reviewed treatment was found.

## A. Best-backed ways to better calls

1. Mark ties where the margin is a coin flip (repo measurement in `call-fix-evidence.md`; Zhang 2020). Makes calls honest; does not raise top-1 agreement.
2. Refit on data from after Nov 30 with stronger shrinkage on pair terms (patches fall inside the fit window; pair terms generalise weakly).
3. Re-roll on expected value. Not significant in the repo measurement; never re-rolling agrees 78.6% with players, so agreement cannot judge it.
4. More context inputs: Ward's gain came from the pool, which the mod already uses as owned-item pairs; the neural net's lead needed about 100,000 drafts.
5. Switching the target to winning: not backed; sources warn it is confounded.

Recommended by the researcher: 2 together with 1.

## B. What documented advisors do that the mod does not

Buildable from this repo's replay data:

- (a) Firestone's pick-rate impact: a hero-card's kept rate among winners minus its kept rate among everyone.
- (b) "Improvement when kept": result when the card was kept against when it was offered and passed.
- (c) Several plain stats beside the verdict.

Not buildable: Dota Plus's live re-suggestion, WPA (needs souls at purchase), DraftRec's personal history.

## C. Proof short of a match

Top-1 agreement with ties counted, match-cluster SE; at 368 matches a gain needs about 1 point to clear 2 SE unpaired; a paired bootstrap over only the sets where the call changed is tighter. Choose settings on the newest 20% of Fit, then look once at frozen Test and the fresh window. Re-roll changes are judged on value, not agreement.

## D. Trust

People abandon an algorithm after seeing it err (Dietvorst 2015) but use it more when they can adjust it (2018). Going against 2 of 11 calls is normal use. Calls that "make sense" need the deciding term shown and an honest tie.

## E. Earlier files against the online sources

- Agree: the 75 to 80% ceiling; imitating high-elo picks as the target; shrinking sparse pair terms; trees gaining about 0.
- Conflict: `scoring-0-5-8.md` favours shrunk win rate alone; sources warn it is confounded.
- Update: the "unverified patch after 11-26" in `calls-0515-match.md` is settled by the patch dates above.
