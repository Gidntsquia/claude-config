# How much of the CI worker sessions was waiting, on what, and which waits were avoidable

Answers: how much time worker sessions spent waiting on tests and CI 2026-12-16/17, share of wall time, minutes per CI round trip, count and length of test/run calls, avoidable waits, did a hook block a commit, how to measure waiting from session logs.

Researched 2026-12-17, 4:49 PM ET, from the session logs in `/home/jaxon/.claude/projects/-home-jaxon-files-claude-config/`. Scripts (scratch, may be gone): `/tmp/claude-1000/s/127659607939/scratchpad/waits2.py` (main), `report2.py` (pushes and CI reads), `report5.py` (`test/run` calls), `dump.txt` (every call).

## Method

One python pass per `*.jsonl`. Each `tool_use` is paired with its `tool_result` by id. Each gap between two message lines goes to the category of the foreground call open across it (CI before test before wait before other when several are open). A gap ending in a task notification for a background call counts as that call's category, so background CI watches are measured from start to notification. A gap ending at a typed user message is user idle; any other gap over 10 min is a stop; the rest is model time. Every row adds up to its wall time. Local-test time counts the whole command, so edits chained in the same command are included.

## Sessions

CI workers (all fable, effort low, first prompt "."): 92ad133c (12-16 7:04–7:10 PM), 0dd67835 (12-16 7:34–8:22 PM), b1f261bc (12-16 9:10–10:57 PM), 25fb0385 (12-16 11:54 PM–12-17 1:10 AM), 2d807f92 (12-17 10:59 AM–4:32 PM).

Left out: three earlier workers on other work (7ea1e5b1, 4925e830, 8e41eedf; 209.8 min wall, 36.9 min of tests, 129.7 min idle); evaluators a655197e, 2806a0c9, ff244af3, 40d3e69c; planners 4542abbd, a0a4c38f, 8d7af196.

## Per session (minutes)

| Session | Wall | Local tests | GitHub CI | Sleeps | Other calls | Model | User idle | Gaps over 10 min |
|---|---|---|---|---|---|---|---|---|
| 92ad133c | 6.3 | 3.2 | 0 | 0 | 0.0 | 3.1 | 0.1 | 0 |
| 0dd67835 | 48.4 | 13.7 | 14.6 | 4.8 | 0.2 | 15.2 | 0 | 0 |
| b1f261bc | 107.9 | 9.8 | 62.8 | 0 | 0.2 | 3.6 | 2.6 | 29.0 |
| 25fb0385 | 76.0 | 2.9 | 64.0 | 0 | 0.0 | 4.9 | 4.2 | 0 |
| 2d807f92 | 333.5 | 16.1 | 115.3 | 0 | 0.2 | 12.4 | 0.8 | 188.9 |

Both long gaps were waits on the user (9:53–10:22 PM after the hand-off; 1:21–4:30 PM after a rejected tool call), not usage-limit stops.

## Totals over the five CI worker sessions

| Category | Minutes | Share of wall | Share of active time (346.5 min) |
|---|---|---|---|
| Wall | 572.1 | 100% | |
| Local tests | 45.5 | 8.0% | 13.1% |
| GitHub CI | 256.6 | 44.9% | 74.1% |
| Sleeps and waits | 4.8 | 0.8% | 1.4% |
| Other tool calls | 0.5 | 0.1% | 0.1% |
| Model time | 39.1 | 6.8% | 11.3% |
| User idle (10 min or less) | 7.7 | 1.3% | |
| Gaps over 10 min | 217.8 | 38.1% | |

Waiting on tests, CI and sleeps: 306.9 min, 53.6% of wall time and 88.6% of active time. Working (model plus other calls): 39.6 min. CI is more than 5 times the local tests. Of the CI minutes, 123.8 were background watches.

## Local test commands

62 `test/run` calls: 41 `--only <feature>`, 14 plain, 7 other. Median 18.9 s, longest 421 s, 58.2 min in all. Four `--only run-agent` runs (416, 421, 339, 346 s) are about 25 of those minutes. Three ended FAIL only on `FAILED time: run took <n> s (limit 10 s)` (24 s, 13 s, 13 s); six printed the line. Four reruns with nothing changed, about 1.1 min together.

## Pushes and the wait to a verdict

13 pushes to `ci-green` plus 5 to a throwaway probe branch (read in 3–7 min each). Median wait from push to verdict about 15 min.

| Session | Push | Run | Wait | Result |
|---|---|---|---|---|
| 0dd67835 | 8:00 PM | 49946730268 | 5 min to first failure, 15 to all jobs | red |
| b1f261bc | 9:20 PM | 49958468707 | 15 | red |
| b1f261bc | 9:35 PM | 49960669144 | 16 | green |
| b1f261bc | 10:26 PM | 49967683763 | 17, then 14 more for `gh run rerun --failed` | red, then green |
| 25fb0385 | 11:58 PM | 49979860255 | 5 | red |
| 25fb0385 | 12:03 AM | 49980482598 | 48 | red |
| 25fb0385 | 12:52 AM | 49987227866 | 16 | red |
| 2d807f92 | 11:00 AM | 50095495059 | not read | macOS got no runner |
| 2d807f92 | 11:05 AM | 50096025192 | 13 | red |
| 2d807f92 | 11:26 AM | 50100928546 | 13 | green |
| 2d807f92 | 11:40 AM | 50104164139 (one of three) | 21 | red (macOS machine) |
| 2d807f92 | 12:08 PM | 50109883957 | 12 | green |
| 2d807f92 | 12:20 PM | three runs of 381fa29 | 12 | red on ubuntu |
| 2d807f92 | 4:32 PM | 50162671696 | not read | red (macOS got no runner) |

Results of the last four rows are from `plans/research/test-wait-ci-runs.md`.

## Avoidable waits, about 84 min

1. 25fb0385, 12:03–1:08 AM: 64 min watching CI through two red round trips, after the user wrote at 12:02 AM "Finish and push. I trust that it worked."
2. b1f261bc, 10:43–10:57 PM: 14 min for `gh run rerun --failed` with nothing changed.
3. Round trips for faults a local command shows: 11:58 PM–12:03 AM (5 min; a `release-tools` machine test a local `bats -f` run showed in seconds) and 12:52–1:08 AM (16 min, the lint `sleep` line; inside item 1). The plain `test/run` 17 s before that push printed only the time-limit line.

Not counted: a background poll of run 49979860255 that kept going 56 min after the run was known red (another wait ran beside it); a `sleep 420` at 12:23 PM that may have outlasted the jobs.

## Commit gate

No hook denied or held back a `git commit`; the one commit-only call took 7 s, and every other commit was chained with test runs and pushes in one command. The four denials found were the usage guard refusing edits of its own files (0dd67835, 7:37–7:39 PM).

## Practices from earlier research that apply

- `deadlock-street-brawl-mod/plans/research/loop-run-0514.md`: account for time from timestamps and keep idle hours apart from active time; name the step that sets the pace (here CI, not local tests); rerun only what changed.
- `deadlock-street-brawl-mod/plans/research/worker-stop-0515.md`: a plan criterion that depends on slow outside arrival ("three green runs on one commit", 15 min each plus macOS queues) makes the worker wait, so the plan should allow for it or leave it out; a background watch dies when the pane is replaced; the 600 s foreground cap pushes long watches into the background.
- A CI wait written as a scheduled check instead of a live watch costs no session time: model time during the waits was near zero.
