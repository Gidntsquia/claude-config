# The next named-calls loop and a third unseen page: what is left and what the script needs

Answers: how many unseen Infernus and Kelvin drafts are left for another fresh page, how loop-end picks its 20 and what a new version changes, why the number-mode loop cannot score a miss from npm run named, which stored calls to hold out after the first six were read, how to make the loop more than a formality.

Researched Dec 16, 2026, 4:44 PM ET.

## Supply for a third page

Counted with the same `draftLists` and `shown` filter `loop-end.ts` uses, all 71 entries of `data/shown-sets.json` and the 25 named calls counted as earlier:
- Infernus logged choices: 131 unseen of 161.
- Kelvin rows of `drafts-new.jsonl.gz` (seed-1 shuffle): 120 unseen of 155.
- All 251 have a call.

## How loop-end picks its 20

`scripts/report/loop-end.ts:126-155`, `scripts/report/judged-drafts.ts:104-111`:
- Infernus = `rest.logged` in `savedChoices` order (log file order, not shuffled), the `PAGE_LOGGED` five removed. Kelvin = `rest.replayed`, hero-12 rows of `drafts-new` shuffled once with `rng(SHUFFLE_SEED=1)`.
- A set is dropped when a `shown-sets` entry matches it by source, round and set or by hero, round, set and cards, when a named call has the same cards, or when it has no `replayCall`.
- It takes the first `FRESH_EACH` = 10 of each list, Infernus first.
- `TAG` = the `package.json` version without dots; output is `report/fresh-${TAG}/` and `report/loop-end-${TAG}.md`. Entries whose `on` equals "the <VERSION> fresh page" are dropped before choosing, so a rerun at the same version redraws the same 20 and a new version draws new sets. Version 0.5.20 in `package.json` writes `report/fresh-0520/` with no code change.
- The page's intro sentence about the take rule is hard-coded (`loop-end.ts:149`).

## Preview of the next page under 0.5.20 with today's call

- Infernus: `console-2026-12-08-0254.log` drafts 31 to 40, one game (r5 s3, r1 s1 to s3, r2 s1 to s3, r3 s1, r3 s2, r3 s2). Drafts 33 (Swift Striker) and 35 (Titanic Magazine) have a bonus whose name was not read. In draft 39 the user re-rolled and the mod takes Lucky Shot.
- Kelvin: matches 154765860, 153230383, 153410758 (2), 153967686, 154823116, 154689288, 153495232, 154864107, 154659723, rounds 1 to 5 mixed; no unread card.

## Tally of the 0.5.19 page

- Drafts 1 to 10, Infernus, log drafts 21 to 30: r3 s1 1, r3 s2 1, r3 s3 2, r4 s1 1, r4 s2 1, r4 s3 1, r5 s1 2, r5 s2 1.
- Drafts 11 to 20, Kelvin replays: r2 s2 3, r3 s2 3, r3 s3 1, r4 s2 1, r4 s3 1, r5 s3 1.
- Every call is a take. No card unread. Bonus names missing on drafts 9 and 2; named on 12 (Swift Striker), 14 (Extra Spirit), 15 (Recharging Rush).
- Draft 8's re-roll box: best 0.33, expected 0.35, gain +0.02, pick gain +0.15 against a keep value of 0.42.

## Named-call format and the held entries

`data/named-calls.json`: `{seeds:[1..10], calls:[{name, said, source?, firm?, held?, reads, accept: string[]}]}`. 25 entries, 3 firm (Fresh 3, 14, 20), 6 held (Fresh 3, 6, 9, 12, 15, 18).

`namedResults(held)` (`scripts/train/named.ts:9-53`) filters on `!!n.held === held`; nothing marks an entry as read. The only record is `plans/loop/held.txt` (6 of 6), which `loop-end` reads. Deleting `"held": true` makes an entry visible with no code change. If `plans/loop/` is archived, `held.txt` goes with it and `loop-end` prints "Held out: not scored" until `--held` is run again. `npm run named` exits 1 on any miss.

## The loop script in number mode

Script: `/home/jaxon/.claude/skills/judge-loop/scripts/judge-loop.py`.
- Needs Metric, Target, Guard and Time limit; Direction defaults to lower. The score is the last number on the last line of stdout plus stderr.
- It passes the moment the kept score is at or below Target, at the baseline or at a round. No confirm pass, no round cap; the only other stop is the time limit. Guard runs on the round's best candidate. A round is 3 candidates.
- Blocker: `metric()` returns an error when the exit code is not 0 ("Metric exit 1 printed no number", line 274; also 270-277, 993-994). `npm run named` exits 1 on any miss, so a baseline with misses stops with an error and a candidate with misses is recorded as a crash. The loop can tell 0 from a crash and nothing else; 0.5.19 passed only because its baseline already scored 0. The Metric has to exit 0 whatever the misses, for example `npx tsx scripts/train/named.ts || true` (tsx, so npm adds no lines after "misses: n"), or a flag in `named.ts`.
- `plans/loop/` now holds a passed run (`state.json`, `results.tsv`, `checked.json`, `page.html`, `round-0`, `held.txt`); with it in place `baseline` returns "passed: ... nothing is left to run". `baseline` refuses uncommitted changes outside `plans/`. Last time the worker moved the whole folder to `plans/archive/loop-0518/`.
- Usage guard: 30 launches a day; `status` and `page` each count (14 of 30 used on Dec 16).

## Version and build state

Version 0.5.19 (`package.json`), last tag `mod-v0.5.19`. vpk 7,555,327 bytes of 7,557,186: 1,859 bytes of headroom. `data/calls-before.json` holds 0.5.18's calls.

## Timings

`npm run named` 8.9 s; `npm run constants` 1.2 s; `npm run golden -- --diff` 95 to 101 s with the game closed, 238 s with Deadlock running; `npm run check` 58 s on Dec 15. Unverified: `npm run loop:end` (not recorded; not run because it writes `report/` and `data/shown-sets.json`).

## Which calls to hold out

| Way | For | Against |
|---|---|---|
| Keep the old six held, never read again | no change | all six pass and none is a re-roll call, so they cannot show a re-roll change firing too often |
| Turn the six visible, hold six new ones | a data-only change; one clean single read | none found |
| Hold every third of the new 20 (3, 6, 9, 12, 15, 18) | 3 Infernus and 3 Kelvin; draft 8 stays visible; draft 9 is a display fault, so holding it costs nothing | none found |

Ranked first: turn the old six visible and hold every third of the new 20, giving 39 visible and 6 held. Reading a holdout repeatedly and choosing the next change from it is what makes it overfit (Dwork et al., "The reusable holdout", https://arxiv.org/abs/1506.02629).

## Making the loop more than a formality

1. Fix the Metric's exit code. Without it no round can score.
2. Commit the baseline before the re-roll change: the 45 calls stored, today's call unchanged, draft 8 accepting only re-roll. The baseline then misses at least 1 and the loop has to find the change in rounds.
3. Report a second number beside the misses and keep it out of the score. `report/calls-proof.md:75-89,127`: the 0.5.19 call says re-roll on 9.0% of 1,000 Test sets and agrees with players on 79.1% (SE 1.3), below never re-rolling at 81.5%; 102 logged drafts call take with the pick gain above the keep value.
4. Earlier practice files (`loop-finish-practices.md`, `loop-pass-with-wrong-calls-0518.md`): one change per candidate, aimed at a named fault; keep a candidate only when it beats the kept best; a round cap of 3 to 5 or 2 rounds with no keep, then the user decides; golden and yardstick are never a Guard; agreement with the user's 177 logged drafts is a sanity check only (SE 2.9); his faults on a fresh page become named calls.
