---
name: judge-loop
description: The build-judge-keep-best loop a worker runs when plans/PLAN.md has a "## Judged loop" section. The worker reads this file when its plan has that section; nothing else loads it.
disable-model-invocation: true
---

# judge-loop

A plan with a `## Judged loop` section asks for a result that is improved in rounds until it passes: each round builds 3 candidates from the kept best, scores them, and keeps one only when it scores lower.
The script `~/.claude/skills/judge-loop/scripts/judge-loop.py` does the scoring and the keeping; run it from the project folder, never read it for instructions.
Each subcommand prints one line, and its files are in the project's `plans/loop/`.
Without the section every subcommand exits 2 with `refused: plans/PLAN.md has no "## Judged loop" section`, because the planner and the user switch the loop on, not the worker.

## The section's lines

| Line | Meaning |
|---|---|
| `Mode:` | `judge` when fresh judges score the result by looking at it or reading it; `number` when a command prints the score. |
| `Wanted:` | Judge mode: the user's description of the result, which each judge is given word for word. |
| `Capture:` | A command, run from the project folder, that writes the files to be judged into the folder `$LOOP_OUT`. Files at the top of that folder are judged as one piece and each subfolder as a piece of its own. Pictures (png, jpg, gif, webp) and text files can be judged. |
| `Guard:` | A command that must exit 0 on a candidate before it is kept, such as the project's tests. |
| `Time limit:` | How long the loop may run from `baseline`, such as `2h` or `90m`. |
| `References:` | Optional, judge mode: paths, comma separated, of what the result is compared with. |
| `Rejected:` | Optional, judge mode, any number of lines: `Rejected: <path> | <words>`, a file or folder the user rejected and the user's words about it. |
| `Accepted:` | Optional, judge mode, any number of lines: `Accepted: <path> | <words>`, a file or folder the user accepted and the user's words about it. |
| `Metric:` | Number mode: a command whose last printed number is the score. |
| `Direction:` | Number mode: `lower` (the default) or `higher`; with `higher` the score is the number negated, so lower is always better. |
| `Target:` | Number mode: the number at which the loop passes. |

## The order

1. In judge mode, put the anchors in `plans/loop/anchors/` before anything is judged, because judges that pass a known-wrong result cannot be trusted with a real one:
   - `wrong-<name>`: one is the first attempt deliberately damaged, and one is an item off the subject;
   - `ref-<name>`: one of the references, when the plan has references and a reference is the same kind of thing as the result (a photo for a photo); leave it out when it is not, and `check` says `no reference anchor`.
   An anchor is a file, or a folder laid out like `$LOOP_OUT`.
   The plan's `Rejected:` and `Accepted:` lines are the user's anchors, and `check` makes them: it copies each path that is not listed under `References:` to `wrong-person-<n>` (rejected) or `ref-person-<n>` (accepted), n being the line's place among those lines. Leave the lines and the copies as they are, because they are the user's judgement; a change to one comes from the user, through the plan. A path that is not there ends `check` with `check: missing: <path>` (exit 2).
2. Run `judge-loop.py check`.
   - Judge mode: it passes when every judge fails each `wrong-*` anchor and no major is confirmed on a `ref-*` anchor. On a miss it names the anchor; tighten `plans/loop/judge_prompt.txt` (or `filter_prompt.txt`) and run `check` again. A clean check freezes both prompts: their hashes go on every results row, and a prompt changed later stops the loop until `check` is clean again and `baseline` has scored the kept best under it. The `Rejected:` and `Accepted:` lines are frozen with them, and a changed line stops the loop the same way.
   - Number mode: it runs `Metric:` and `Guard:` once and says what they gave.
3. Commit the first attempt and run `judge-loop.py baseline`, which scores it as the kept best. The time limit counts from here.
4. Repeat rounds until `round` prints `PASS`, `passed:` or `stopped: time limit`:
   1. Read `plans/loop/faults.md` (the judges' confirmed faults of the kept best) and, after `judge-loop.py history`, `plans/loop/history.md`; pick the fault to work on, and leave a change that a `discard` row already tried.
   2. Build one change in the working tree and run `judge-loop.py cand K "<the fault worked on>" "<the change>"` for K = 1, 2, 3. Make one change per candidate, because a candidate with two changes cannot say which one moved the score. `cand` commits the tree on branch `loop/r<N>-c<K>`, runs `Capture:` and puts the working tree back on the kept best, so the next candidate starts from it.
   3. Run `judge-loop.py round`. It scores the three, and the lowest is kept only when its score is below the kept best's and `Guard:` exits 0 on it; otherwise all three are discarded and git stays on the kept best.
5. Run `judge-loop.py page` after a round, when the loop ends, and whenever the user asks how it is going; it writes `plans/loop/page.html` for a person to read, with every picture built in, so the page alone can be copied or sent.

`judge-loop.py status` prints the round, the kept best and the time used, and ends with the user's anchors as `person anchors: <r> rejected, <a> accepted`.

## What the lines mean

- A row of `plans/loop/results.tsv` per candidate: round, candidate, commit, score, `keep` or `discard`, cost, ET time, prompt hashes, the fault and the change.
- Judge mode's score is the number of major faults, over 3 fresh judges, that a second fresh session confirmed against the files. 0 is a pass only after the same files and the anchors were judged once more: `PASS` is printed when the result scores 0 again and the anchors hold. `pass not confirmed` names what failed, and the loop goes on from there.
- `stopped: time limit, kept best <commit> score <n>` ends the loop: `cand` and `round` do nothing after it.
- A line that says `not judged` or `run round again` means a judge session failed; run the same subcommand again, and sets already judged are not judged twice.
- After the references, a judge's first turn lists every `Rejected:` and `Accepted:` path with its label, its files and the user's words, word for word (the `=== PERSON` section of each prompt is the text above them). When the set being judged is one of those anchors and is not also listed under `References:`, its own entry is left out.
- A judge is given the description, the references and one candidate's files, in a neutral folder. Keep it that way when a prompt is tightened: a prompt names no candidate, round, score or earlier version, because a judge that knows a set is a revision judges the change instead of the result.

A judge is a headless session on Opus at medium effort with no tools, capped at 6 dollars and 40 turns, two at a time; a round of 3 candidates starts 12 sessions.

## Gotchas

- Judged loop (`skills/judge-loop/`, hidden by `disable-model-invocation: true`): `scripts/judge-loop.py` reads the `## Judged loop` section of the project's `plans/PLAN.md` (found from the working folder upward) and keeps everything in `plans/loop/` (`state.json`, `results.tsv`, `round-<n>/cand-<k>/out/`, `anchors/`, the project's own copies of the two prompts, `page.html`). Judges run in `~/.cache/judge-loop/j<k>`. Its tests use the stand-in `test/fixtures/judge-loop/claude`, whose replies are set by tokens in the judged text (`MAJORS=`, `REJECT=`, `SEQ=`, `GARBLE`).
