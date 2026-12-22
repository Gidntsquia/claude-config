# Where the CI and local waits come from today, and what running less would save (2026-12-18)

Answers: minutes per CI job and step now, which job decides the verdict, Mac no-runner losses, tests per job, red runs by cause, is main protected, minutes saved by dropping jobs or tiers from pull requests, nightly full run.

Researcher, `gh` on Gidntsquia/claude-config, 9:37–9:41 PM ET.

## Workflows

- `install.yml`: on release, workflow_dispatch, push to main, every pull_request, cron `17 7 * * 1`. No `concurrency`, no `paths`, no `needs:` between test jobs.
  - `test`: matrix ubuntu-latest, macos-15, windows-latest; 60 min. Quick (`TEST_JOBS` 5 on macOS, else 4); `test/run --only windows-install` on Windows; off Windows, `machine: touched` then `machine: rest` on a pull request, `test/run machine` on push (20 min each, `TEST_JOBS` 3 macOS, 4 Linux).
  - `docker`: ubuntu, `test/run docker`.
  - `wsl`: windows-latest; setup-wsl, quick, machine steps, `test/run wsl --release`.
  - `repeat-shard`: schedule or dispatch, 2 OS x 10 shards, `bin/release/repeat 30` each, 350 min timeout; then `repeat`.
- `rerun-mac.yml`: on workflow_run failure or cancelled, runs `.github/scripts/rerun-mac.sh <run id>`.

## Job minutes, last 30 runs (11 push, 19 pull request; 12-17 9:03 PM to 12-18 4:58 PM ET)

| job | PR median / worst | push median / worst |
|---|---|---|
| macOS | 9.0 / 15.0 | 8.5 / 11.1 |
| WSL | 5.8 / 34.7 | 5.3 / 16.4 |
| Windows | 5.1 / 6.7 | 5.7 / 7.8 |
| Ubuntu | 4.2 / 15.7 | 4.8 / 15.3 |
| Docker | 1.9 / 2.1 | 1.9 / 2.2 |

- macOS ended last in 26 of 30 runs.
- Mac queue: 10 min in 4 runs, 5 min in 2. The Mac job got no runner in 4 of 19 PR runs (50379972737, 50374365320, 50356214509, 50345938602 twice).
- WSL's 34.7 was the setup-wsl hang (50365342174); Ubuntu's 15.7 and 15.3 were hung tests.

## Steps of run 50396906151 (push to main, 4:58 PM ET)

- macOS 6.5 min after a 10.1 min queue: setup 30 s, quick 28 s, machine 331 s (450 to 493 s in other runs).
- Ubuntu 3.8 min: setup 15 s, quick 13 s, machine 195 s.
- WSL 4.7 min: setup-wsl 53 s, quick 13 s, machine 198 s, wsl 3 s.
- Windows 5.5 min: setup 30 s, quick 206 s, windows-install 90 s.
- Docker 2.0 min: 107 s for 1 test.

## Tests per job

- Ubuntu: quick 305 (7 skipped), machine 485 (44 skipped).
- macOS: quick 305 (12 skipped), machine 435 (17 skipped), `left to Linux: 5 files`; 71 machine files, 978 file-seconds on 3 slots.
- WSL: quick 305, machine 485 (46 skipped), wsl 4.
- Windows: quick 305 (120 skipped), windows-install 8; no machine tier.
- Docker: 1.

## Red runs on main since 12-11: 6 of 16

50378375056 (refused download), 50371905383 (Windows test over its limit), 50355400977 (hung tests), 49971842362 (no Mac runner), 49929038489 and 49903917873 (Windows Git Bash path defects in shipped tools, plus test and runner failures). 4 of 6 were test machinery or CI only; none of the 3 on 12-18 was a shipped defect.

## Local, scratch clone of 4e8cb43

- Plain `test/run` on a clean tree: 2 files, `PASS 7 tests`, 0.65 s then 0.51 s.
- `test/run --only test-runner`: `PASS 55 tests`, 63.9 s and 58.3 s (test-run-change.bats 23 to 27 s, test-run-release.bats 13 s, release-tools.bats 7 s).

## Protection

main is not protected: `gh api repos/Gidntsquia/claude-config/branches/main/protection` gives 404, rulesets `[]`. Nothing on GitHub gates a merge.

## What a pull request waits for

- Full verdict over 19 PR runs: median 9.7 min, best 6.0, worst 50.4. 4 of 19 lost the Mac job and took 23 to 50 min; 2 more waited in the Mac queue (14.1, 18.9 min).
- First verdict: Docker 1.9 min; Ubuntu quick 0.5 to 0.7 min into its job; touched machine files about 1.7 min in; with a change to `test/run`, `test/lib`, `test/helpers` or `.github`, the Mac's 450 to 493 s come first (50390636007, 50395236953).

## Savings on a green pull request (9.7 min today)

| change | new verdict | saved |
|---|---|---|
| machine tier on Linux only | about 6 | 3.5 min |
| Mac runs only its Mac-only files (5 files, 188 file-s) | about 6 | 3.5 min |
| drop WSL and Windows alone | 9.0 | 0.5 min |
| drop WSL and Windows with either of the first two | 4.2 to 4.8 | about 5 min |
| machine tier halved in file-seconds | about 6 | 3 to 4 min |

Only taking the Mac job off pull requests removes the no-runner loss (15 to 40 min in about 21% of runs).

## Ways to run less

1. Job-level `if:` so the Mac and WSL jobs run on push to main and schedule only; Ubuntu, Windows quick and Docker on every pull request. Gives up: a Mac or WSL break shows after the merge.
2. A nightly or weekly full run: the Monday cron exists; `test`, `wsl`, `docker` skip it today.
3. Mac on pull requests limited to Mac-only files. Gives up: shared code under bash 3.2 and BSD tools until main.
4. Path filters: little gain here.
5. A required check on Ubuntu only.
6. `concurrency` with cancel-in-progress: frees runners, shortens nothing.

Recommended by the researcher: 1 with 2.
