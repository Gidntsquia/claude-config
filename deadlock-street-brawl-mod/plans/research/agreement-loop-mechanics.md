# Number-mode judge loop for an agreement score: how the loop script behaves

Answers: what number mode of the judge loop needs in a plan, how Metric and Guard run, does it guard against overfitting, does an old plans/loop collide, which loop practices apply to a held-out agreement score.

Researched Dec 15, 5:15 PM ET. Sources: `~/.claude/skills/judge-loop/SKILL.md:16-44`, `~/.claude/skills/judge-loop/scripts/judge-loop.py`.

## Section lines

- The script reads the last `## Judged loop` heading. Needed: `Mode: number`, `Metric:`, `Target:`, `Guard:`, `Time limit:`. `Direction:` is optional (default `lower`); `Capture:` is optional in number mode.
- `Target:` must parse as a float. `Time limit:` is a sum of `<n>d`, `<n>h`, `<n>m` tokens and counts from `baseline`; a clock time fails.
- With `Direction: higher` score and target are negated, so lower always wins inside the script.

## A round

- The worker runs `cand 1..3`. Each commits the working tree to `loop/r<N>-c<K>`, runs Capture and Metric on that branch, then checks out the kept best.
- `round` needs exactly 3 candidates, takes the best score (ties to the lower K) and keeps it only when it is strictly better than the kept best and Guard exits 0 on it. Then the home branch is fast-forwarded.
- Stops on `PASS` when the kept score reaches Target, or on `stopped: time limit` (checked only when `cand` or `round` starts). No round cap, no confirm pass.

## How Metric runs

- `bash -c "<Metric>"` in the project root, in place, on the candidate's checked-out tree. No worktree.
- Timeout 1,800 s for Metric, Capture and Guard alike. A 7-minute metric is allowed but runs once per candidate: about 21 min a round.
- The score is the last number on the last line of stdout followed by stderr. A non-zero exit is a CRASH even when a number was printed, so `npm run yardstick` and `npm run calls:proof` cannot be the Metric as they are; a wrapper must print the bare number last and exit 0.

## No protection against overfitting

- No second metric, no held-out score. Guard is an exit code only and gets no score from the script (`judge-loop.py:1033-1046`).
- A held-out check exists only if the Guard command does it itself and stores its own reference number.
- `cand` runs `git add -A` on everything outside `plans/loop/`, and the Metric runs on the candidate's tree, so a candidate can edit the Metric's own script or data unless the plan forbids it or the Guard checks it.

## The old plans/loop collides

- `plans/loop/state.json` is the Dec 14 judge-mode run, `passed` at round 11. With it in place `baseline`, `cand` and `round` return the old passed line and do nothing; `check` overwrites `checked.json`.
- The folder must be moved aside before `check`. It is gitignored, so the move is untracked.

## Run-agent job

- No job is pending. Job #125 (worker, 12:12 AM ET Dec 16) was cancelled about 4:52 PM ET Dec 15. `plans/WORKER_NOTES.md` "Waiting" is stale on this.

## Practices that apply

- Keep only what beats the kept best (built in).
- Cap rounds and no-gain rounds in the plan; the script has only Time limit and Target (`loop-finish-practices.md`, "Stop rules and the last fault").
- One change per candidate (`loop-finish-practices.md`, "Practices that apply here").
- Targeted feedback: number mode writes no faults file, so the worker needs per-slice misses from its own runs (`claude-config/plans/research/converging-loop-outside.md`, "Outside Anthropic").
- Metric on one set, Guard on a separate held-out set (`converging-loop-outside.md`, "C. Failure modes"; `loop-tools-precedent.md`, "Gates reported").
- Metric and guards the worker cannot edit (`loop-tools-precedent.md`, "Gates reported").
- A margin of 1 to 2 SE before a keep counts, since the noise here is sampling error of the set.
- Middle rounds stay visible and a person signs off.

## Practices that do not apply (no judge)

Anchors, `check` calibration, hashed prompts, 3 judges, second and confirm passes, capture size, per-round judge cost, blind panels.
