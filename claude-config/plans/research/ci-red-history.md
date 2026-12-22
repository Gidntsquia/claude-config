# CI red, Dec 2026: history of the failures and state of the remotes

Answers: when GitHub CI last passed on main, which commit broke Windows, which jobs fail per run, whether it is one break or several, PR #5's state, whether main and the wiki are pushed.

Researched 2026-12-16, 6:53 PM ET. Times are ET.

## Last green, first red

- Last fully green push run on main: 46292847126, commit d3bf827, 2026-11-29 1:01 PM, all four jobs passed.
- Last run that concluded success at all: weekly run 47916139680, d3bf827, 2026-12-07 3:51 PM, all 20 repeat shards passed.
- First failing push run after it: 48388323495, commit a4bb68f, 2026-12-09 2:38 PM. Only `test (windows-latest)` failed: `FAIL 1 of 558`, `assistant server: the projects root is $ASSISTANT_FILES, else projects in claude-config.json, else files in the home folder`.

## Jobs per run, last 10 on main (newest first)

| Run | Commit | When | Result |
|---|---|---|---|
| 49929038489 | 75f2879 | 12-16 6:12 PM, push | Windows failed (`FAIL 4 of 265`, including `time: run took 135 s (limit 30 s)`); macOS cancelled, no runner picked it up; Ubuntu and docker passed |
| 49903917873 | 7d1a692 | 12-16 4:01 PM, push | Windows failed (`FAIL 7 of 265`); macOS failed (`FAIL 3 of 265`, and `test/run machine` timed out at 20 min); docker failed; Ubuntu passed |
| 49457831170 | a4bb68f | 12-14 10:47 PM, weekly | Ubuntu shards 0–9 and macOS shard 1 failed; `repeat` failed |
| 48388323495 | a4bb68f | 12-09 2:38 PM, push | Windows failed only |
| 47916139680 | d3bf827 | 12-07, weekly | all passed |
| 46505121250 | d3bf827 | 11-30, weekly | repeat shards Ubuntu 9 and macOS 1 failed |
| 46292847126 | d3bf827 | 11-29 | all passed |
| 46291854078 | 06674e3 | 11-29 12:50 PM | all passed |
| 45855703236 | acdf0fc | 11-26 11:07 AM | all passed |
| 45853815371 | 1864e65 | 11-26 10:55 AM | `install (macos-latest)` failed |

Windows has failed in every push and PR run since 12-09. Docker and macOS failed once (49903917873).

## Commits between green and red

- d3bf827..a4bb68f holds two commits. 2e45f12 (committed 11-29, first pushed 12-09) changes `assistant/assistant.md`, `assistant/mcp/server.py` and `test/quick/assistant.bats` (+20 lines): the test that fails on Windows from then on. a4bb68f touches only `skills/weekly-roundup/`.
- Merge 7d1a692 then brought 76 commits onto main, among them 17e8c9d (test/run one file at a time, fastbats), 43f9364, 4369d7c, 04743f2, 209150c, be9b701 (time limits, release gate) and 23318f9 ("CI: windows-install step").

## One break or several

Several independent breaks:

1. A Windows-only break from commit 2e45f12: the assistant projects-root test, failing in every push and PR run since 12-09.
2. More Windows failures from merge 7d1a692: an agent-prompts research-pick test, a phone-pictures relative-path test, test-runner tests, and `time: run took 135–193 s (limit 30 s)` (`TEST_MAX_RUN_S` of 30 on macOS and Windows now applies to a run of the whole quick tier).
3. Failures seen only in run 49903917873: macOS (a fastbats test, a phone screens test, run 50 s over its 30 s limit, machine step timeout at 20 min) and docker.
4. The weekly run: the usage-guard suite in its 11:40 PM to midnight ET window, plus one occasional run-agent failure on macOS.

## Other annotations on run 49929038489

- `test (macos-latest)`: "The job was not acquired by Runner of type hosted even after multiple attempts"; notice "Due to capacity constraints, jobs targeting macOS arm64 runners may experience longer queue times". Cancelled after 15 min, no step ran. A GitHub capacity problem.
- Warning on docker, Ubuntu and Windows: "Node.js 20 is deprecated … actions target Node.js 20 but are being forced to run on Node.js 24: actions/checkout@v4, astral-sh/setup-uv@v5". A warning only.

## PR #5 and the remotes

- PR #5, branch `planner-phased-plans` ("Planner: one plan in phases, a fresh worker per phase"), is open, head 49b9183, not in main. Its run 49166193830 failed only Windows, `FAIL 1 of 655`, the same assistant projects-root test.
- Nothing waits to be pushed: main is `## main...origin/main`, remote head 75f28795 equals local HEAD; the wiki is `## master...origin/master` at 90a9ec3, with one untracked file, `AI-Tells.md`. The last evaluation's "committed but not pushed" item is closed.
- README.md has no CI badge; line 7 is a fixed status line ("Last full run: 2026-11-29 … Windows: not run"), not updated from these runs.

## Practices that apply

- Bats is the judge: plain `test/run` locally uses fastbats and only the touched features, CI runs bats over every quick file, so a green local change run does not predict CI. CI's settings locally: `CI=true TEST_ENGINE=bats`.
- AGENTS.md: there is no Windows machine here; a Windows fix is checked by pushing and reading the `test (windows-latest)` log.
- TESTING.md trust row: "the Windows CI job broke unseen because CI ran only at a release".
- `gh run view --log-failed` returned 0 lines for these runs; `gh api repos/:owner/:repo/actions/jobs/<id>/logs` works.

## Not settled

- Whether `test/run` is meant to apply `TEST_MAX_RUN_S` to the full quick tier under `CI=true`.
