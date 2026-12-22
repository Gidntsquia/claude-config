# Where a person's judgement fits in judge-loop.py

Answers: how judge-loop.py scores and passes, what its anchors and state files are, whether it can reach a person, where the earlier skip-human-input decision was made, which places can take a person's verdict and at what cost.

Read 2026-12-12, 11:10 PM ET. Script: `skills/judge-loop/scripts/judge-loop.py`.

## A. Subcommands and last lines

Dispatch in `main` (1174-1205). Each prints one line; a stop exits 1, usage or refusal 2.

- `check`: `check: clean, every judge failed <n> wrong anchor(s) [and confirmed no major on <n> reference anchor(s) | (no reference anchor)]; prompts frozen at <h> and <h> ($x)` or `check: missed: ...` (702-709).
- `baseline`: `baseline: <sha> score <n>` plus pass and faults clauses (829-839).
- `cand K "<fault>" "<change>"`: `round <n> candidate <k>: <sha> on loop/r<n>-c<k>; captured <f> file(s) ...` (886-889).
- `round`: `round <n>: kept candidate <k> <sha> score <s> (was <s>)` or `... no candidate beat ...; all discarded` (944-964).
- `history` (990), `status` (1006-1007), `page`: `page: plans/loop/page.html, <n> round(s), $<x>` (1171).
- After a run ends, `cand` and `round` print `passed: kept best ...` or `stopped: time limit, kept best <sha> score <n>` (733-739).

## B. Score and PASS

- `JUDGES = 3` (40), fresh headless sessions, 2 at a time (42; `judge_sets` 572-613). One more session (`second_pass`, 539-563) answers CONFIRM or REJECT on every claimed major.
- `marks`: FAIL for a judge with any confirmed major, else PASS (608). `score`: the sum of confirmed majors over the 3 judges (609). No vote, no weights.
- A candidate is kept only with the lowest score, below the kept best's, and `Guard:` exiting 0 (918-935).
- PASS in judge mode: at a kept score of 0, `confirm_pass` (742-780) judges the kept files and every anchor again; `ok = score == 0 and not misses` (763). Number mode: `score <= goal` (831, 953).

## C. Anchors

- Files or folders in `plans/loop/anchors/` named `wrong-*` or `ref-*` (631-641).
- `check` refuses without a `wrong-*` anchor (684), judges every anchor, writes `check.tsv`, fails if any judge passes a wrong anchor or a ref anchor has a confirmed major (`anchor_misses`, 644-656), else writes `checked.json`, which freezes the prompts by hash.
- A miss at `confirm_pass` deletes `checked.json` and sets `pending` (775-780).
- No anchor or label comes from a person today: the worker makes them (`SKILL.md:30-35`).

## D. What a judge is given

- Templates `skills/judge-loop/prompts/judge.txt` and `filter.txt` (55), copied by `check` to `plans/loop/judge_prompt.txt` and `filter_prompt.txt` (677-679); only those copies are hashed (244-247). The `Wanted:` line is not hashed.
- First turn (`opening`, 515-520): the intro with `Wanted:` word for word, then the references. Each later turn: one piece's files. Pictures go as base64 image blocks (344-352). No tools; judges run in `~/.cache/judge-loop/j<k>`.
- The prompt says: "Where the description and the reference material differ, the description decides".

## E. State files

- `state.json`: `start`, `start_et`, `home`, `round`, `cands` {`sha`, `branch`, `fault`, `change`, `crash`, `dir`, `score`}, `mode`, `ends`, `kept` {`sha`, `score`, `out`, `result`, `hashes`}, `pending`, `passed`, `confirms`, `extra_cost`.
- `results.tsv` columns (53): round, cand, commit, score, verdict, cost, time, prompt, filter, fault, change, dir.
- Also: `checked.json`, `check.tsv`, `faults.md`, `faults.tsv`, `history.md`, `page.html`.

## F. Reaching a person

- The script cannot: no `input(`, no pause, no file it waits for. The one waiting state is `pending` (a 0 awaiting its second judging; 863-864, 1001-1002).
- `agents/worker.md:54-55`: only a pass or the time limit ends the loop. `agents/planner.md:226`: the time-limit menu is the only question asked.
- No line in the script, SKILL.md, planner.md, worker.md or evaluator.md says human input is skipped.

## G. The earlier skip decision

`plans/archive/PLAN-2026-12-12-standard-worker-judge-converging-loop.md`, lines 9-12: the user wrote that they would not have seen any results before the judge came in, so they could not pass in things they had rejected or passed; the confirmed reading was "nothing else from the user before the loop", and "The worker makes the anchor images at the beginning".

## H. The time limit's clock

- `left()` and `status` use now minus `st["start"]` on the wall clock (262-263, 996), so idle time between sessions counts: 7.12 h, then 9.05 h.
- The page uses the last finished round's end minus start (1097): 0.5 h.
- A wait for a person would use up the limit unless it is left out of `left()`.

## I. Tests

- `test/quick/judge-loop.bats` (9), `judge-loop-number.bats` (10), `judge-loop-pass.bats` (2), `judge-loop-docs.bats` (7); `test/machine/judge-loop.bats` (3). Fixture `test/fixtures/judge-loop/two-rounds/`.
- Stand-in `test/fixtures/judge-loop/claude` tokens: `MAJORS=<n>`, `MINORS=<n>`, `REJECT=<m>`, `SEQ=<name>:a,b,c`, `GARBLE`.
- Feature id `judge-loop` (`test/features.txt:31`).

## J. Four places a person's judgement can enter

1. Person-labelled anchors checked before the loop starts: a `person-` prefix or labels file in `anchors()` and `anchor_misses`, one check test. The user had nothing to label before the first run; they do now (the rejected kept result).
2. A person's verdict before PASS is final: a new `verdict accept|reject "<why>"` subcommand. A reject copies the kept `out/` to `anchors/wrong-person-<n>/`, removes `checked.json` and sets `pending` (the path at 775-780 already does this). Needs a `person` state key, status and page wording, `ready()` stopping at "waits for the person", the clock paused while waiting, 2-3 tests in `judge-loop-pass.bats` using `SEQ=`.
3. The person's notes on the judges' line: a notes file in `opening()`, hashed with the prompts, one test. Risks tuning the judges to the notes.
4. A person's pick every N rounds: blocks unattended rounds, spends the wall-clock limit, most state and page work.

Researcher's recommendation: 2, with a reject saved as a person-labelled `wrong-*` anchor. It reuses the anchor, check and `pending` machinery, asks the person once per pass, and turns the rejection into a held-out label like the one that fixed capybara round 13.

## K. Earlier practices that apply

- Calibrate against outputs the owner rejected, and one they accepted (`capybara-loop-review.md:103`).
- Count caught failures and passed good outputs separately (`loop-proof.md:10, 30`).
- A frozen anchor set the judges never trained on (`loop-proof.md:16-19`).
- Judge a pass twice because of judge noise (`capybara-loop-review.md:99`).
- Show the no-loop output blind beside the kept result (`loop-proof.md:31`).
