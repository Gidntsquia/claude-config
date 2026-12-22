# Item win bias and how other draft advisors mix win data with expert picks (online, 0.5.17)

Answers: do items look winning for reasons other than the item, how do 17lands, HearthArena, LoL and Dota advisors correct win-rate bias, how to mix a win value with what strong players keep, how to validate an advisor when win data and experts disagree.

Online researcher pass of 2026-12-16, about 9:12 to 9:14 AM ET. Where a page could not be opened the line says "snippet".

## 17lands (Magic draft data)

- Definitions: GIH WR is the win rate of games where the card was drawn; GND WR where it was in the deck and never drawn; IWD is the difference. Source: https://mtgazone.com/17lands-in-defense-of-the-data/ (17lands' own definitions page returned only its title to the fetch, so second-hand).
- Documented biases: game length (GIH WR leans to controlling decks), opening-hand win rate leans to cheap cards, games-played win rate mostly measures deck strength, IWD is volatile, 17lands users win about 56% so the baseline is not 50%, hard archetypes post win rates below their potential. ALSA, a pick measure, is called "least biased". Sources: the MTGAZone page; https://articles.starcitygames.com/2021/03/25/using-17lands-com-as-a-resource-to-improve-at-limited/ (snippet).
- Corrections proposed: compare against the colour-pair average, not 50%; read several metrics together; shrink thin cells with a beta prior, (wins+10)/(games+20), in place of a 200-game cutoff, with fitted priors of alpha 77, beta 60 on one set (https://github.com/bstaple1/MTGA_Draft_17Lands/issues/5); a 2026 paper argues IWD is not a causal estimate of picking a card (https://arxiv.org/abs/2604.18314, abstract only, no numeric correction).
- Unverified: 17lands' own statement on selection bias by who drafts a card. Search snippet only; no 17lands page found.

## HearthArena and HSReplay

- HearthArena tier scores combine "statistical analysis and practical experience"; editors adjusted nearly all 1,500+ cards; win rates alone are called noisy; pick rates and "which cards players choose or reject despite our recommendations" are used. A planned data-only mode is kept separate. No weights or formula published. Source: https://www.heartharena.com/blog/the-big-heartharena-tierlist-overhaul
- HSReplay arena data is win-rate based; Arena Tracker shows the HearthArena tier and HSReplay win rates side by side without merging (https://triodo.gitbook.io/arena-tracker-documentation/en/drafting-tab, snippet).

## Published draft and item work

- OpenAI Five: item purchasing was scripted, not learned (https://arxiv.org/pdf/1912.06680, snippet).
- JueWuDraft: target is win; a value network trained on its own agents' matches between random teams, with MCTS on top; avoids human selection bias by making its own data (https://arxiv.org/pdf/2012.10171, snippet).
- DraftRec (WWW 2022): a pick recommender and a match-outcome predictor together; evaluated on recommendation accuracy, outcome prediction and a user survey (https://arxiv.org/abs/2204.12750).
- Dota-350k item recommendation: pure imitation of the next purchase; no win target, no handling of buyer bias (https://arxiv.org/abs/2201.08724, snippet). "Art of Drafting" uses a team win-rate predictor as reward and limits data to one skill band (https://arxiv.org/pdf/1806.10130, snippet).

## Win-more and snowball confounding

- LoLTheory: Mejai's has about an 80% win rate because nobody finishes it in a losing game; Zhonya's looks weak because it is bought in losing games; high-win-rate off-meta items are bought by one-tricks ("The item isn't good. The players are."). Their fix adjusts for gold difference, player champion skill and enemy matchup (https://blog.loltheory.gg/in-game-item-recommendations/).
- An Aalto master's thesis (2024) proposes "mean win probability added" from a game-state win-probability model (https://sal.aalto.fi/publications/pdf-files/theses/mas/tjal24a_public.pdf, snippet only; the PDF could not be read).
- iTero conditions champion win rate on being ahead at 10 minutes (https://www.itero.gg/articles/snowballatility, snippet).
- No published study was found of how much these adjustments change item rankings.

## Combining an imitation prior with a win value

- piKL (KL-regularised search): maximise value while paying a KL penalty toward a human imitation policy. In chess, Go and Diplomacy it matches or beats imitation at predicting human moves and is much stronger; mild regularisation beat unregularised search by about 5% in score and 6% in human prediction; DiL-piKL outscored all 62 humans in a 200-game tournament (https://arxiv.org/abs/2112.07544; https://arxiv.org/pdf/2210.05492, snippets).
- TD3+BC: objective is lambda times Q minus the squared distance to the data's action, lambda = alpha / mean|Q|, alpha 2.5; the balance is "highly susceptible to the scale of Q", hence the normalisation (https://arxiv.org/abs/2106.06860, snippet).
- Unverified: AlphaGo's expert-move policy prior in search; no call made, budget.

## Deadlock statistics sites

- deadlock-api.com reports item statistics with confidence intervals, filterable by rank, patch, mode and date; no caveat on item win rates (https://deadlock-api.com/).
- deadlocklabs.gg, metabot.gg and Statlocker report item win and pick rates; Deadlock Labs warns that win rates are unstable early in a patch; Tracklock weights win rate 80% and pick rate 20% (https://deadlocklabs.gg/items/, snippet).
- deadlock.coach has Street Brawl per-hero item pages; the page fetched returned 404.

## Answer A: keeping a win value from overrating items that come with winning

Four ways in the sources: condition on game state (here the score before the round stands in for gold); win probability added from a state model; adjust for who buys (this model's per-player term already does); make the data yourself (not possible here). Thin cells: beta or L2 shrinkage toward a prior.

Researcher's recommendation: add score-before-round, and its interaction with the item, as a covariate beside the per-player term, because it is the one documented confounder the model can see and the existing terms do not cover. No source measures the size of the effect. No source speaks to cooldown or utility items being underrated; that half of the idea is unsupported.

## Answer B: mixing the win value with what strong players keep

Four forms: a KL regulariser toward the imitation policy (piKL); value plus an imitation penalty scaled to the value's size (TD3+BC); an editorial blend with pick-rate feedback (HearthArena); a Bayesian prior for thin cells (17lands tool). No source documents a hard veto. No advisor found trusts raw win data alone.

Researcher's recommendation: a KL or score-scaled regulariser toward the high-elo keep model with a tunable weight, because it is the only form with published evidence of being both stronger and closer to experts; a mild weight still lets the win value overrule players where the data are strong.

## Answer C: validating when the win metric and experts disagree

- piKL reports strength and human-prediction accuracy together.
- Draft-bot work measures top-1 and top-3 agreement with human picks only (https://arxiv.org/abs/2009.00655; https://github.com/ttew-bu/drafting-research).
- DraftRec adds outcome prediction and a user survey. HearthArena reviews cards by hand and tracks picks made against its advice.
- No source runs a fixed set of expert-labelled cases as a pass or fail test.

Researcher's recommendation: report the win metric and agreement with high-elo keeps side by side, and keep the user's rejected calls as a regression set (closest documented practice: HearthArena's expert review).
