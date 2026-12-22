# What sets a judge round's length, and how the loop resumes

Answers: why judge loop rounds are slow, which judge-loop.py settings change round time, how to resume a stopped loop, how a pass is decided, how long the Guard takes, what a faster round gives up.

Researched 2026-12-14 12:43 PM ET from `/home/jaxon/files/claude-config/skills/judge-loop/` and this repo's `plans/loop/`, `plans/ev8/`, `plans/checks/`, `plans/WORKER_NOTES.md`.

## The tool's files

- `/home/jaxon/files/claude-config/skills/judge-loop/`: `SKILL.md` (54 lines), `scripts/judge-loop.py` (1209 lines), `prompts/judge.txt`, `prompts/filter.txt`. Worker agent file: `/home/jaxon/files/claude-config/agents/worker.md`.
- This repo's run went through a wrapper, `plans/loop/judge.py`, which loads the unchanged script and swaps in a time limit from `plans/loop/limit.txt` (117106 s), because the plan line "until 10:00 AM ET" does not parse. The wrapper uses `limit.txt` only when the `Time limit:` line contains "until 10:00 AM ET"; any other line goes to the stock parser.

## Settings that fix a round's size

All are constants in `judge-loop.py`; no plan line, flag or environment variable changes them.

- `JUDGES = 3` (line 40), `CANDS = 3` (line 41), `AT_ONCE = 2` (line 42, "the usage guard allows two headless sessions at once").
- `round` refuses to score without exactly 3 candidates (lines 903-904); a crashed candidate counts toward the 3 and is not judged (line 905).
- One round starts 3x3 judges plus 3 second-pass sessions, 12 in all, 2 at a time (SKILL.md:54; lines 585-595).
- Each judge: Opus, medium effort, `--max-budget-usd 6`, `--max-turns 40` (lines 48-50). `STEP_TIMEOUT = 900` s a reply (line 43), `COMMAND_TIMEOUT = 1800` s per Capture, Guard or Metric (line 44). A failed session is retried once (line 495). `TEXT_LIMIT` 60,000 characters a file.
- No time cap per round: `Time limit:` is checked only when `cand` or `round` starts (lines 844-855), so a started round runs to its end.
- Capture runs once per candidate, inside `cand` (line 877). Guard runs once per round, only on the lowest-scoring candidate when it beats the kept best (lines 921-927). The worker also ran the Guard on every candidate before judging; that was its own practice.
- Anchors are re-judged only in `confirm_pass`, when a kept best scores 0 (lines 742-751). The "second pass" is one session per set that confirms or rejects the majors (lines 539-563).
- No cache of verdicts for unchanged files. A whole set's `result.json` is reused if written without error under the same prompt hashes (lines 581-584); an interrupted set is judged again in full.

## Measured round times in this repo

- Round 7: captures 7:47-7:53 AM ET Dec 14, judging ended 8:22 AM ET, so judging took about 29-35 min.
- Each judge session: 298-420 s at about 30 turns (one turn per piece, 28 pieces), close to the 40-turn cap. Second passes: 10-41 s.
- Building 3 candidates: about 10 min.
- Kept-best rounds ended 40, 38, 40 and 55 min apart. The 2 h and 3.6 h gaps were pauses at the 5-hour usage limit.
- Total wall time 34.5 h, of which about 22 h was the gap between the baseline (1:41 AM ET Dec 13) and round 1 (11:50 PM ET Dec 13).
- Cost: about $24-27 a round; the one confirmation $18.97.
- Sources: mtimes under `plans/loop/round-7`, `round-8`; `plans/loop/results.tsv`; `state.json` `ends`; WORKER_NOTES.md "Loop ended".

## Resuming

- `plans/loop/state.json` keeps the start time (1:41 AM ET Dec 13), round 8, the kept best 65fb3f6 at score 1, and round 8's three built candidates (6bb032e, b086842, 36ed71e, stacked, unjudged). `checked.json` is valid, so the anchors and frozen prompts stay.
- `python3 plans/loop/judge.py round` judges round 8's candidates as they are. `baseline` again would refuse ("already scored").
- A new `Time limit:` does not restart the clock: `left()` = limit minus (now minus the baseline start) (line 263). The limit has to be the roughly 35 h already used plus the new time; `Time limit: 40h` runs to 5:41 PM ET Dec 14. Raising `limit.txt` works the same way.

## How a pass is decided

- Score = confirmed majors summed over the 3 judges; minors never count; no vote, no weights (lines 608-609).
- A candidate is kept only when its score is below the kept best's and the Guard exits 0.
- PASS: the kept best scores 0, then 0 again in `confirm_pass`, with all 3 judges failing every `wrong-*` anchor and no confirmed major on any `ref-*` anchor (line 763). Here that second check judges 6 sets, 24 sessions.
- "Score 1": one judge claimed one major somewhere in the 28 pieces of 65fb3f6 and the second pass confirmed it.
- In round 6 a 0 (f1886ad) re-judged as 2, so there was no PASS (`state.json` `confirms`).

## What can be judged

- The tool judges whatever Capture writes and splits it with `items_of`: top-level files are one piece, each subfolder its own piece (lines 303-322). It cannot itself pick changed files or files with an open fault.
- `scripts/judge-capture.ts` writes 28 folders in 0.93 s; one judge turn per module, so a smaller Capture cuts a judge's turns in proportion. Capture is a plan line.

## Guard times

- `npm run check` test step: 25.0 s (`plans/checks/check-run.log:139`), 44.6 s (`plans/ev8/check-main.log:146`), 97.7 s (`plans/checks/check-0513.log:168`); no total found for tsc, oxlint and prettier.
- `golden.ts --diff`: 100.6 s for 21 logs (`plans/ev8/golden.txt:2`); 238 s on 65fb3f6 with Deadlock running.
- `tells.ts`: 1.15 s, exit 0.
- `npm run yardstick`: 35.3 s (`plans/ev8/clean.txt:34`); 14-20 s in the S4 notes; 60-62 s with the game running.
- Whole Guard: about 2.5-6.5 min, once per round, against 29-35 min of judging.

## Who builds

- The worker builds the candidates itself, one after another: one change in the working tree, then `cand K` commits it, runs Capture and resets the tree to the kept best (SKILL.md:40). No sub-sessions.
- `worker.md` front matter: `model: sonnet`, `effort: medium`; this run's worker was launched on Opus medium, which overrides it. Judges are always Opus medium (line 49).

## Ways to shorten a round

1. Judge round 8's three built candidates after raising the limit: skips the 10 min build. Plan line (`Time limit:`).
2. A lighter Guard such as `golden.ts --logs <n>`: saves 1-3 min a round. Plan line (`Guard:`).
3. A worker on Sonnet: building is about 10 of 40 min. Launch choice.
4. A Capture of fewer modules: judge time scales with pieces (about 11 s a turn). Plan line (`Capture:`).
5. Fewer candidates or judges, a per-round time cap, a judge model other than Opus, more than 2 sessions at once: need a tool change in claude-config, or a wrapper that patches the constants the way `judge.py` patches `seconds`. `AT_ONCE` is capped by the usage guard.

The 34.5 h were mostly usage-limit pauses and the 22 h gap before round 1, not the rounds.

Recommended by the researcher: (1) with the full Capture, 3 judges and the Guard unchanged; judging takes about 30 min plus about 20 min for the confirmation of a 0.

## What each gives up

- Fewer judges: fewer draws against judge noise (about ±10 in Slowpoke; a 0 became 2 here in round 6); a wrong anchor is failed by fewer judges.
- Fewer candidates: a round tests fewer changes. Here the candidates are stacked anyway.
- A smaller Capture: the score stops being comparable with the kept best's 28-piece score of 1; `confirm_pass` re-judges only the captured subset, so a PASS would not cover the other modules; unchanged files can still draw a new major on a fresh judging.
- A shorter Guard: the golden replay catches behaviour changes under `src/draft/`, which the judge cannot see.
- Sonnet for building: no measure on record.
- A per-round cap: it would cut off a confirmation already running, which then waits as `pending`.
