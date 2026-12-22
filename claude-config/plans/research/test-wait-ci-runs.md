# How long a CI verdict takes on GitHub, where the minutes go, and ways to cut the wait

Answers: how long each install CI run and job took 2026-12-16/17, queue time for a macOS runner, jobs that got no runner, which job decides the verdict, minutes per step, ways to shorten the CI wait, is main protected.

Researched 2026-12-17, 4:47–4:50 PM ET, with `gh run list --workflow install` and `gh api repos/Gidntsquia/claude-config/actions/runs/<id>/jobs`. Raw data and scripts: `/tmp/claude-1000/s/127659607939/scratchpad/ci/` and `/tmp/claude-1000/s/127659607939/scratchpad/bin/an.py`, `an2.py` (scratch, may be gone).

## Totals

- 23 `install` runs from 2026-12-16 12:00 AM ET to 2026-12-17 4:47 PM ET: 14 red, 8 green, 1 cancelled; 4 pushes to `main`, 19 pull-request runs on `ci-green`.
- Minutes from push to a full verdict: median 15.0 over the 22 runs not cancelled, longest 60.4 (49979860255, Intel macOS). Over the 8 green runs: median 13.3, longest 30.8.
- The run times sum to 435.9 min. Counting each minute once, a run was going for 323.3 min (5.4 h): the most a watching session could have waited. The jobs used 703.8 runner-minutes.
- The macOS job finishes last in 22 of 23 runs.
- 3 of the 14 red runs were red only because the macOS job got no runner; 2 more had that on top of a real failure.

## Per job (jobs that got a runner)

| job | median queue min | median run min | longest run |
|---|---|---|---|
| macOS (`macos-latest`, `macos-15`) | 0.1 (longest 10.1) | 13.6 | 22.0 |
| macOS Intel (n=2) | 0.1 | 54.0 | 60.4 |
| WSL | 0.0 | 5.4 | 7.2 |
| Windows | 0.0 | 4.8 | 6.5 |
| Ubuntu | 0.0 | 4.5 | 11.1 |
| Docker | 0.0 | 2.0 | 3.6 |

Five macOS jobs never got a runner and were cancelled by GitHub at 15.0 min with no step run: 49929038489, 49971842362, 50095495059 (`macos-latest`); 50112757277, 50162671696 (`macos-15`). Three more waited 10.1, 10.0 and 5.0 min for one (49903917873, 50112899112, 50104164139). That is 75 min of no-runner waits and 25 min of queueing with no test running. `macos-15` got no runner 2 times in 10, `macos-latest` 3 in 11. Run 50162671696 started alone, 4 h after the one before, and still got none, so spacing runs out does not prevent it.

## Per step, median over the 8 green runs

- macOS: `test/run machine` 11.2 min (longest 13.6), `test/run quick` 0.7, setup steps 0.1–0.2 each.
- Ubuntu: machine 3.8, quick 0.3.
- WSL: machine 4.0, setup-wsl 1.1, quick 0.3.
- Windows: quick 3.0, `--only windows-install` 1.4.
- Docker: `test/run docker` 1.8.

All non-macOS jobs are finished by about 7 min; macOS by about 13.6.

## Per run (ET)

| run | sha | branch | event | created | result | wall min |
|---|---|---|---|---|---|---|
| 49903917873 | 7d1a692 | main | push | 12-16 4:01 PM | failure | 32.1 |
| 49929038489 | 75f2879 | main | push | 12-16 6:12 PM | failure | 15.0 |
| 49946730268 | ac147cf | ci-green | PR | 12-16 8:00 PM | failure | 15.7 |
| 49958380036 | b868ab4 | ci-green | PR | 12-16 9:20 PM | cancelled | 1.2 |
| 49958468707 | 54e0a14 | ci-green | PR | 12-16 9:20 PM | failure | 14.1 |
| 49960669144 | 198d6e8 | ci-green | PR | 12-16 9:36 PM | success | 15.2 |
| 49963014194 | 8ae2b50 | main | push | 12-16 9:53 PM | success | 14.3 |
| 49967683763 | 18a5c55 | ci-green | PR | 12-16 10:26 PM | success (attempt 2) | 30.8 |
| 49971842362 | e7d8ff0 | main | push | 12-16 10:57 PM | failure | 15.0 |
| 49979860255 | 6889914 | ci-green | PR | 12-16 11:58 PM | failure | 60.4 |
| 49980482598 | 2ee4218 | ci-green | PR | 12-17 12:03 AM | failure | 47.8 |
| 49987227866 | 899994e | ci-green | PR | 12-17 12:52 AM | failure | 15.2 |
| 50095495059 | 9b154e8 | ci-green | PR | 12-17 11:01 AM | failure | 15.0 |
| 50096025192 | 8bf2ebb | ci-green | PR | 12-17 11:05 AM | failure | 12.8 |
| 50100928546 | 2bf5135 | ci-green | PR | 12-17 11:26 AM | success | 12.2 |
| 50103968912 | a444276 | ci-green | PR | 12-17 11:40 AM | success | 10.1 |
| 50104050076 | a444276 | ci-green | PR | 12-17 11:41 AM | success | 10.5 |
| 50104164139 | a444276 | ci-green | PR | 12-17 11:41 AM | failure | 19.8 |
| 50109883957 | ea853cb | ci-green | PR | 12-17 12:08 PM | success | 11.8 |
| 50112757277 | 381fa29 | ci-green | PR | 12-17 12:21 PM | failure | 15.1 |
| 50112899112 | 381fa29 | ci-green | PR | 12-17 12:22 PM | success | 23.4 |
| 50113017459 | 381fa29 | ci-green | PR | 12-17 12:23 PM | failure | 13.2 |
| 50162671696 | 8b01c2f | ci-green | PR | 12-17 4:32 PM | failure | 15.1 |

The three runs each on a444276 and 381fa29 were the "three green runs on one commit" attempts.

## Per job per run (queue/run minutes; NR = no runner, cancelled at 15.0)

- 49903917873: docker 0.0/0.2 fail; win 0.0/5.2 fail; ubuntu 0.1/11.1 ok; mac 10.1/22.0 fail
- 49929038489: docker 0.0/0.9 ok; mac NR; ubuntu 0.0/10.3 ok; win 0.0/4.0 fail
- 49946730268: wsl 0.0/1.5 fail; win 0.0/6.5 fail; docker 0.0/2.0 ok; ubuntu 0.0/3.6 ok; mac 0.1/15.6 fail
- 49958380036: all five cancelled at about 1.1 min
- 49958468707: wsl 0.1/5.4 fail; mac 0.0/14.1 ok; docker 0.1/2.3 ok; win 0.0/3.5 fail; ubuntu 0.1/4.3 ok
- 49960669144: wsl 0.0/5.3; mac 0.0/15.2; docker 0.0/2.7; win 0.0/3.7; ubuntu 0.0/4.5, all ok
- 49963014194: wsl 0.0/5.2; docker 0.1/2.0; mac 0.1/14.2; win 0.0/5.0; ubuntu 0.0/4.5, all ok
- 49967683763: attempt 1: docker 0.1/2.2 ok; ubuntu 0.1/4.1 ok; mac 0.1/16.4 fail; wsl 0.1/5.3 ok; win 0.1/4.8 ok. Attempt 2: mac 0.1/13.9 ok
- 49971842362: wsl 0.0/6.9 ok; docker 0.1/1.9 ok; mac NR; win 0.0/5.0 ok; ubuntu 0.0/5.3 ok
- 49979860255: wsl 0.0/4.7 fail; mac-intel 0.1/60.4 cancelled; ubuntu 0.0/3.8 fail; docker 0.0/2.0 ok; win 0.0/4.5 fail
- 49980482598: docker 0.0/2.7 ok; mac-intel 0.0/47.7 fail; wsl 0.0/6.2 ok; ubuntu 0.0/4.8 ok; win 0.0/4.7 ok
- 49987227866: docker 0.0/3.6; ubuntu 0.1/5.4; mac 0.1/15.1; win 0.1/4.7; wsl 0.0/6.2, all fail (lint `sleep` rule)
- 50095495059: docker 0.0/2.1 ok; mac NR; win 0.0/6.2 fail; wsl 0.1/5.0 ok; ubuntu 0.1/4.8 ok
- 50096025192: wsl 0.0/6.6 ok; win 0.0/6.3 ok; ubuntu 0.1/5.5 ok; mac15 0.1/12.7 fail; docker 0.1/2.2 ok
- 50100928546: win 0.0/4.3; mac15 0.1/12.1; docker 0.0/2.1; wsl 0.0/5.9; ubuntu 0.0/4.4, all ok
- 50103968912: docker 0.1/2.3; wsl 0.1/7.0; win 0.0/5.6; mac15 0.1/10.1; ubuntu 0.1/4.3, all ok
- 50104050076: ubuntu 0.0/4.6; win 0.0/4.7; docker 0.0/2.0; wsl 0.0/7.2; mac15 0.0/10.5, all ok
- 50104164139: docker 0.0/1.8 ok; wsl 0.0/6.4 ok; win 0.0/3.7 ok; mac15 5.0/14.7 fail; ubuntu 0.0/4.1 ok
- 50109883957: mac15 0.1/11.8; ubuntu 0.0/4.6; win 0.0/6.0; wsl 0.0/6.7; docker 0.0/2.0, all ok
- 50112757277: docker 0.1/1.9 ok; wsl 0.0/5.0 ok; win 0.0/6.2 ok; ubuntu 0.1/4.8 ok; mac15 NR
- 50112899112: wsl 0.0/5.3; mac15 10.0/13.3; ubuntu 0.1/3.7; win 0.0/5.8; docker 0.0/1.9, all ok
- 50113017459: wsl 0.0/5.4 ok; docker 0.0/2.1 ok; win 0.1/6.0 ok; mac15 0.1/13.1 ok; ubuntu 0.0/4.4 fail
- 50162671696: wsl 0.0/6.7 ok; docker 0.3/1.8 ok; mac15 NR; win 0.0/4.7 ok; ubuntu 0.1/5.3 ok

## First failing step of each red run

49903917873 docker `test/run docker`, Windows and macOS quick | 49929038489 Windows quick, macOS no runner | 49946730268 WSL clone step, Windows quick, macOS machine | 49958468707 WSL quick, Windows quick | 49971842362 macOS no runner only | 49979860255 WSL machine, Ubuntu machine, Windows quick, Intel macOS cancelled at the 60-min job limit | 49980482598 Intel macOS machine | 49987227866 all five on the lint `sleep` rule | 50095495059 Windows quick, macOS no runner | 50096025192 macos-15 machine | 50104164139 macos-15 machine | 50112757277 macOS no runner only | 50113017459 Ubuntu machine | 50162671696 macOS no runner only.

## What bounds the wait in `.github/workflows/install.yml` today

- `test` job: `timeout-minutes: 60`, `fail-fast: false`, matrix `[ubuntu-latest, macos-15, windows-latest]`.
- Quick step `TEST_JOBS`: 6 Windows, 5 macOS, 4 Linux. Machine step: `timeout-minutes: 20`, `TEST_JOBS` 3 macOS, 4 Linux.
- `docker` 30 min; `wsl` 60 min with a 10-min setup step and a 20-min machine step.
- No `concurrency` key (runs of one branch never cancel each other) and no `paths` filter.
- Triggers: release, workflow_dispatch, push to `main`, every `pull_request`, schedule.
- `main` is not protected and has no ruleset (`gh api .../branches/main/protection` gives 404 "Branch not protected"; `.../rulesets` gives `[]`), so nothing on GitHub requires these checks before a merge.
- GitHub Free: 20 concurrent jobs, 5 concurrent macOS jobs; the 15-min "not acquired" cancel is GitHub's own.

## Ways to cut the wait, ranked by minutes saved

1. Run macOS only where it is needed (push to `main`, before a release, nightly, on a label), or keep it on each push with no session waiting for it. About 6 min off every green round trip, 15 min off each of the 5 no-runner runs, 5–10 min off the 3 queued ones.
2. A session stops at the first red job instead of waiting for the last. Red runs wait about 15 min for macOS even when Windows or WSL failed at 4–6 min; 49987227866, 49958468707, 50095495059 and 49929038489 each had a verdict 9–11 min earlier. `fail-fast: true` does this for the `test` matrix only.
3. A short first job (lint plus the Ubuntu quick tier, about 1 min) that the others `needs:`. It would have stopped 49987227866 at 1–2 min instead of 15; it adds about 1 min to every green run.
4. `concurrency` with `cancel-in-progress: true`: no single verdict gets shorter, but replaced runs stop holding macOS runners (49979860255 ran 60 min after 49980482598 replaced it). It also cancels deliberate repeat runs of one commit unless they use another group.
5. Sharding the macOS machine tier: 11 min to 4–6, but more macOS jobs in a pool that already fails to start them. Not advised.
6. Path filters: little, almost every push touches tests or CI.
7. Caching: at most 0.3 min a job.

With 1 and 2 a green verdict is about 7 min and a red one 4–6 min.

Sources: docs.github.com "Control workflow concurrency", "Actions limits", "GitHub-hosted runners reference"; isdown.app incident 372369 (macos-15-arm64 queue delays).

## Earlier numbers now out of date

- `plans/research/test-speed.md`: macOS job 6.7–9.9 min is now 13.6 median; Windows 5.8–9.7 is now 4.8.
- `plans/research/ci-red-gaps.md`: "macOS machine step 62–130 s" is now 11.2 min median at `TEST_JOBS` 3.
- `AGENTS.md`: "start a run of the same commit after the one before it has its macOS runner" did not prevent 50162671696.
- `plans/WORKER_NOTES.md:75` lists the no-runner failure under `macos-latest` only; `macos-15` has it too.
