# Why the 0.5.18 judged loop passed with 8 of 20 unseen calls wrong

Answers: why the judged loop passed at score 0 while the user faulted 8 of 20 fresh calls, what judges were given and counted, how to make the loop's score track the user on unseen drafts, number mode on named calls, script options, cost per round, fresh sets left.

Researcher, Dec 16 2026, 3:33 PM ET. Sources: `plans/loop/` (judge_prompt.txt, filter_prompt.txt, faults.tsv, state.json, results.tsv, round folders), `~/.claude/skills/judge-loop/scripts/judge-loop.py`, `scripts/train/named.ts`, `scripts/report/judged-drafts.ts`, `scripts/report/loop-end.ts`.

## What the judges were given

- Wanted line: the three old calls plus "A selection that is close to the best pick is much better than a selection of the totally wrong item, or a reroll call when a good item is available."
- One `Rejected: plans/rejected-0517 | ...` line; no Accepted, no References.
- Capture: 10 `example-NN.txt` (the rejected page's sets) and 20 `fresh/fresh-draft-NN.txt`, each with cards, tier, cost, the three hover values, plate, strong players' kept share, call, margin, re-roll numbers, what the player did.
- Anchors: wrong-damaged, wrong-offsubject, wrong-person-1 (the 10 PNGs). All wrong anchors, none a reference.
- A fault counts only when rated major and confirmed by the second pass. Prompt: "Rate the difference major when a person would notice it at a glance, without comparing closely, and minor when it shows only on close comparison."; "Something the description is silent on is a difference only when it works against what the description asks for." The filter prompt rejects a claim "when the difference shows only on close comparison".

## What the judges said about fresh drafts

- The same 20 fresh files were judged in all six captures (same md5), so they were a fixed judged set, not held out.
- Confirmed majors on fresh drafts: 1 of 9 rows of faults.tsv (baseline, fresh draft 16, re-roll called with Phantom Strike A ++ on offer; round 1 candidate 1 fixed it). The other 8 rows are example 10 (the Kinetic Dash misread).
- On the kept best eba5773 all three judges gave OVERALL=nothing for fresh; judge 3 gave 2 minors at confidence 2 (drafts 13 and 15).
- Judges argued from kept shares and win values but rated it minor:
  - Round 2 c1, judge 3: "On Kelvin, the call should be Stamina Mastery ... or at least not a weapon item that strong players never take on Kelvin | the call is Escalating Resilience, kept on Kelvin in 0 of 13 sets ... | fresh draft 13 ... | minor | 2"
  - Round 0, judge 2: "Fresh draft 15 calls Dispel Magic over Superior Cooldown by +0.10 ... strong players kept Dispel Magic on Kelvin in 0 of 6 sets and Superior Cooldown in 14 of 28 ... | minor | 2"
  - Round 2 c1, judge 1: "OVERALL=nothing ... where the call differs from the player's pick (drafts 13, 14 and 15), it differs to a close runner-up, not to a wrong item."
- Capture fresh draft 3 (Dispel Magic over Spirit Rend, kept 26% against 41%, the user took Spirit Rend) drew no fault: nothing in the text says the share should outweigh the win value.

## Why the loop passed

All four causes hold; the strongest is that the score could not register game sense.

1. The score counted only confirmed majors; the "notice at a glance" test and the filter turned game-sense doubts into minors at confidence 2 (drafts 13 and 15 flagged, not counted).
2. The Wanted line names 3 calls and one general sentence; the 5 named calls were a Guard, not the score. The pass came when those held and example 10 was fixed.
3. Judges have no item knowledge beyond the capture's shares and values and deferred to the mod's own win value.
4. The stop rule ends at the first 0 confirmed twice.

## The script: stop rule and options

- `/home/jaxon/.claude/skills/judge-loop/scripts/judge-loop.py` (1,327 lines). Plan keys: Mode, Wanted, Capture, Guard, Time limit, References, Metric, Direction, Target.
- Judge-mode stop: a kept best at 0 is judged once more with every anchor (`confirm_pass`, lines 855-895); passes when the second score is 0 and every judge fails every wrong anchor.
- Any number of `Rejected: <path> | <words>` and `Accepted: <path> | <words>` lines (line 106), judge mode only (line 153). `References:` is comma-separated paths.
- No cap on capture file count; each text file cut at 60,000 characters; each top-level file group or subfolder is one piece, one more turn per judge.
- No held-out option: whatever Capture writes is judged. Holding sets out is done in the Capture script (`judged-drafts.ts` writes `fresh(0)`, `loop-end.ts` writes `fresh(10)`).
- Changing Wanted, person lines or prompts changes stored hashes, so `check` runs again.

## Number mode

- Needs `Metric` (a command whose last printed number is the score) and `Target`; `Direction` lower or higher. Passes as soon as the kept score reaches the target: no second scoring, no anchors, no judge sessions. Rejected/Accepted lines are ignored.
- `npm run named` ends "named calls: <passed> of <N>", so its last number is N, not the misses. As written it cannot be the Metric; it needs a final line with the misses count.

## Cost and time of the 0.5.18 run

- 2:52 to 3:12 PM ET Dec 16, 0.36 h of 8 h. Baseline 1.4 min, round 1 10.6 min, round 2 6.4 min, then the confirm pass.
- Judge cost per candidate $1.09 to $1.76, $8.38 in all, plus $5.79 for the confirm pass: $14.17.
- Per-session cap `--max-budget-usd 6 --max-turns 40`, opus at medium effort, 2 at once.

## Fresh sets left

- No overlap between capture fresh (Infernus logged rest[0..9], Kelvin shuffled rest[0..9]) and the page (rest[10..19] of each). Some matches repeat across the two.
- Kelvin: `drafts-new.jsonl.gz` holds 413 matches, 321 Kelvin sets, 45 marked bad; about 251 unshown (approximate).
- Infernus logged choices: about 122 unshown. Unverified (not recounted through `savedChoices`).

## Ways to make the score track the user

1. Number mode on a growing named-calls file with part held out: the 13 calls with accept lists; Metric prints misses on the visible part; held-out part read once at the end. Needs nothing new from the script. Exact, $0 a round in judges, but scores only labelled drafts.
2. The 13 calls as worked examples for judges: one `Rejected:` line per faulted draft folder in his words, `Accepted:` for the ones he passed. Supported now; every judge turn grows.
3. A written item rubric from the user in `References:` or Wanted. Supported; he has to write it.
4. A per-round user check on a few fresh drafts: no human step in the script; done by hand between rounds, each disagreement a new Rejected anchor.

Researcher's recommendation: (1) as the score, with (2) for what named calls miss, because his calls are exact labels and the judges showed they will not count game sense as major.

## Practices from earlier research that apply

- Check the judge against the person; disagreements become anchors; 20 to 50 real failures before trusting a judge (`human-check-of-judge.md`).
- Show the person sets the judges never saw, with a held-out slice read once (`judge-loop-facts-0517.md`, `loop-run-0516-why-small.md`).
- Golden and yardstick are never a Guard (`check-information-per-minute.md`).
- A stop rule with no source ends the loop early: 0.54 h of 4 h on Dec 15, 0.36 h of 8 h now (`loop-run-0516-why-small.md`).
- Agreement with the user's 177 logged drafts is a sanity check only, SE 2.9 (`advice-measure-0516.md`).
