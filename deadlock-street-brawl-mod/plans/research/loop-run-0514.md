# The code judge loop's run of Dec 13-14: rounds, times, the open fault, round 8

Answers: how long each code judge loop round took, where the time went, which fault is still open at 65fb3f6, what round 8 left on disk, what the loop cost, what a resumed loop reuses.

Researched 2026-12-14 12:43 PM ET from `plans/loop/state.json`, `results.tsv`, `faults.tsv`, `faults.md`, `check.tsv`, folder mtimes under `plans/loop/round-N/`, `refs/heads/loop/*` commit times and `plans/WORKER_NOTES.md:962-1040`. All times US Eastern. Nothing was built or judged for this file.

## Rounds

| Round | Start - end | Wall | Scores (c1, c2, c3) | Kept |
|---|---|---|---|---|
| 0 baseline 61b8257 | Dec 13 1:28-1:41 AM | 13 min | 71 | 61b8257 |
| 1 | Dec 13 1:41 AM-11:52 PM | 1,331 min (about 45 active; judging 11:16-11:50 PM) | 71, 52, 62 | c2 d5366db |
| 2 | 11:52 PM-12:32 AM Dec 14 | 40 min | 25, 35, 49 | none (the 25 failed the Guard on unused export `BUILD_FIT_WEIGHT`) |
| 3 | 12:32-2:34 AM | 121 min (usage stop 1:04-2:00) | 23, 17, 9 | c3 cf834dc |
| 4 | 2:34-3:11 AM | 38 min | 17, 6, 6 | c2 6e98a21 (tie: lower number) |
| 5 | 3:11-3:51 AM | 40 min | 1, 4, 1 | c1 bc2ca26 |
| 6 | 3:51-7:43 AM | 231 min (usage stop 4:13-7:00) | 7, 0, 3 | c2 f1886ad at 0; confirm pass 7:30-7:43 found 2 (duplicate `redraw` in `draw.ts`, fallback at `fitted.ts:78`), so no PASS |
| 7 | 7:43-8:24 AM | 42 min | 3, 1, 4 | c2 65fb3f6 at 1 |
| 8 | from 8:24 AM | judging 8:33-8:48, stopped by the 5-hour usage limit | none | - |

Kept-best majors by round: 71, 52, 9, 6, 1, 0 (then 2 on confirm), 1.

## Where a round's time goes

- Round 4: build about 6 min, judging 29 min, Guard on the winner about 3 min; 38 min.
- Round 7: build about 10 min, judging 29 min, Guard about 3 min; the confirm pass before it 13 min.
- Judging took 27-32 min in every round: 9 judge sessions two at a time (`AT_ONCE = 2`), 5-6 min each over 28 pieces, then 3 second-pass sessions of 1-3 min.
- Order: build and Capture, judging, second pass, Guard. Only the judges run side by side. The worker also ran the full Guard before each `cand` (not timed in any log).
- Every candidate is judged in full, 28 pieces by 3 judges, even when it changes one file.
- Unverified: time of each Guard part inside a round; no per-run log in `plans/loop/`.

## The idle hours

- Wall time 34.5 h (Dec 13 1:28 AM to the stop message at 12:00 PM Dec 14); judging itself about 4.2 h; about 26 h idle.
- Dec 13 1:48 AM-11:16 PM: 21.5 h with no section in WORKER_NOTES.md; cause not on record.
- Usage-limit stops on Dec 14: 1:04-2:00 AM, 4:13-7:00 AM, 8:49 AM-12:00 PM. The notes say the usage guard allowed "about two rounds" per 5-hour window.

## The open fault

- `src/draft/items.ts:4-5`: `export const norm = (s: string): string =>` / `String(s || '')`. Judge's wording: "no fallback on a value the type already fixes | `s` is typed `string`, yet it is wrapped in `String(s | | '')` as if it could be null | items.ts:5-5", confidence 3 (`plans/loop/faults.tsv:466`).
- Only judge 2 raised it as a confirmed major, in 2 of 22 judged sets (1.2 and 7.2). The line is in every kept best from 61b8257 to 65fb3f6; other sets name it as a minor.
- The `|` separator of the FAULT line collides with `||` in code, so the stored quote reads `String(s | | '')` (`faults.tsv:165`, `:466`).
- A code change removes it: `loop/r8-c1` (6bb032e) drops `String(s || '')`, one file, recorded guard-clean by the worker (not rerun for this file).
- It is a noise-level claim: each 0 tends to bring new low-confidence claims, not the same one.

## Round 8 on disk

- `git status` clean, HEAD 65fb3f6 on `master`, no stashes, one worktree.
- `loop/r8-c1` 6bb032e: `norm` loses `String(s||'')`. `loop/r8-c2` b086842: c1 plus `SLOW_STEP_MS`. `loop/r8-c3` 36ed71e: c2 plus the reason for `IMBUE_MIN_MATCHES`.
- Judging saved in part: cand-1 all 3 judges done, second pass stopped at piece 21 ($7.46); cand-2 judge 1 done, judges 2 and 3 stopped at piece 21 ($2.48); cand-3 stopped at piece 1. The script says "judged sets are kept" on a rerun of `round` (`judge-loop.py:913`); a set written with an error is judged again in full (`:581-584`).
- Old branches `loop/r1-c1` to `loop/r7-c3`, `approach-a/b/c` and `merge` still exist.

## Cost

- Rounds 0-7 $193.53; confirm pass $18.97; anchor checks $22.67; round 8 so far $9.94; about $245 in all. About $25 and 12 launches a round.

## Time limit

- PLAN.md: "until 10:00 AM ET on 2026-12-13"; at 11:20 PM Dec 13 the user moved it to 10:00 AM Dec 14. `plans/loop/limit.txt` holds 117106 s from the baseline start (Dec 13 1:28:13 AM), ending 9:59:59 AM Dec 14.
- Stop line: "stopped: time limit, kept best 65fb3f6 score 1 (34.5 h used of 32.5 h)" at 12:00 PM Dec 14.

## What a resumed loop reuses (under `plans/loop/`)

- `judge_prompt.txt`, `filter_prompt.txt` (hashes 7e79dcb7e0654792, f6557f640c6bd1b9, locked in `checked.json`).
- `anchors/wrong-head`, `wrong-planted`, `wrong-offsubject`, `ref-valve`, `ref-imba`; all held in check run 2 and in the confirm pass of 7:43 AM Dec 14.
- `state.json`, `results.tsv`, `faults.tsv`, `faults.md`, `check.tsv`, `claims.py`, `claims.html`, `page.html`, `round-0` to `round-8`, `check/`, `confirm/run-1`.
- `limit.txt` and `judge.py` (the 26-line wrapper): both carry the passed limit and must change before a resume.

## Researcher's recommendations

- Judge round 8 as it stands, then stop at the first 0 the confirm pass upholds.
- Judging and usage limits set the pace, not builds: start rounds right after a usage reset (12:00 PM, 5:00 PM).
- Judging only changed modules: this researcher points at a `reused` path (`judge-loop.py:916`); `plans/research/loop-round-speed.md` "Settings that fix a round's size" reads that reuse as per whole set only. Treat per-module reuse as not available without a wrapper or tool change.
