# What similar draft advisors rest their call on (0.5.17)

Answers: do other draft and augment advisors rank by win rate, by what experts or top players pick, or a blend; does any advisor call a skip or re-roll by a number; which re-roll route is nearest to them.

Researcher pass of 2026-12-16, 10:15 to 10:25 AM ET. Four pages could not be read (Blitz, HSReplay Arenasmith, Dot Esports, a TFT guide); lines marked "snippet" rest on search snippets.

## The advisors

- HearthArena: editors set card scores by hand, checked against statistics and against which cards players pick or reject against the advice; no formula published. https://www.heartharena.com/blog/the-big-heartharena-tierlist-overhaul
- 17lands tools: rank by win rate, mainly games-in-hand win rate. MTGA_Draft_17Lands turns it into z-scores and letter grades, filters by deck colours, keeps expert tier lists as a separate drop-down, and dropped its Bayesian-average option in Sep 2023. https://github.com/bstaple1/MTGA_Draft_17Lands . Untapped Draftsmith rates 1 to 55 from game data (snippet).
- Draftsim: experts rate each card 0 to 5 by hand plus a colour bonus; no synergy model (snippet). https://draftsim.com/methodology/
- Teamfight Tactics: MetaTFT's in-game augment screen shows an expert tier and playstyle tags and no stats (Riot policy); no re-roll advice. tactics.tools and OP.GG show average placement by stage, filterable by rank. https://ghost.metatft.com/how-to-use-the-metatft-app
- League Arena: Metabot ranks augments by win rate; MetaSRC shows tiers with pick rate; no tool gives re-roll advice (snippets).
- Hearthstone Battlegrounds: HSReplay shows average placement and pick rate. Firestone sorts by `trueRank = averagePosition + 3 * standardError`, which pushes thinly sampled heroes down. https://github-wiki-see.page/m/Zero-to-Heroes/firestone/wiki/Battlegrounds-Meta-Stats-for-Heroes
- Dota Plus: item suggestions from "millions of recent games at each skill bracket", popularity within a bracket, no win-rate figure (snippet). An Ability Draft developer notes early picks show lower win rates "because they cost an early draft pick" (snippet).

## Published reasoning on bias

Firestone's 3-SE penalty is the one published fix for options with few games. Riot restricted augment win-rate data in TFT patch 13.12, reverted it, and the designer later called the ban "naive" (snippets). None of these sources measures the bias.

## Answer A: expert picks, win data or a blend

- Expert or top-player picks: Draftsim, MetaTFT in game, Dota Plus.
- Win data: the 17lands tools, Untapped, Firestone, HSReplay, Metabot.
- Blend: only HearthArena, by hand, no formula. No tool publishes a weighted blend.
- Common pattern: win value as the main score, the top-player signal as a separate, smaller guard.

## Answer B: "none of these is good"

No advisor found makes a skip or re-roll call by a number; they show a score per option and leave the re-roll to the player. The one written rule is a TFT community heuristic: re-roll anything worse than your best by tier list (snippet, https://bunnymuffins.lol/augment-guide-for-set-13/). A numeric re-roll trigger is the mod's own design.

## Answer C: which route is nearest

- Nearest: the kept-share bar (R3b of `no-good-card-signal-0517.md`): win data ranks the cards and the top-player signal steps in only where win data is least trusted, like HearthArena's pick feedback and Firestone's SE guard.
- Farthest: an imitation model making the re-roll call (2A and 2C of `pick-model-routes-0517.md`); no advisor does this, and its good grades are partly circular.
- Weakest on evidence: the normal-mode buy share (`free-shop-share-test-0517.md`), though it is the Dota Plus pattern.
- Researcher's recommendation: the kept-share bar, with an optional small kept-share nudge on the card pick.

## Not verified

HearthArena's own account of deck adjustment; how Untapped's rating is computed; Blitz Arena methodology (403); HSReplay Arenasmith scoring (403); any advisor with a numeric re-roll trigger (none found); whether the kept-share bar's extra re-rolls win more rounds.
