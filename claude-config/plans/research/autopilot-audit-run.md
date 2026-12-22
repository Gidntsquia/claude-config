# Research: run 1207-aa23 from its logs (read 2026-12-07, about 3 PM ET)

Written by the planner from the researcher's reply. Run folder: `/home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/` (`RUN/` below). Interactive logs: `~/.claude/projects/-home-jaxon-files-mcps-assignment-creator-2/`. All times ET, 2026-12-07.

## Timeline

| Time | Event | Source |
|---|---|---|
| 1:20:39 PM | director session starts (90003681) | JSONL |
| 1:21 to 1:33:58 PM | 17 questions in 5 menus, the last "Ready to start the unattended run?" | JSONL |
| 1:33:20 PM | DIRECTIVE.md written; trial of the checks 0 of 18 on the empty repo | `RUN/results/try.*` |
| 1:34:18 PM | `start --builders 3` | `state.json` started |
| 1:34:33 PM | orchestrator session starts (b8aceea7) | JSONL |
| 1:34:45 PM | builders launched | `state.json` launched |
| 1:56:23 PM | b1 finished (2e7b673) | `RUN/jobs/b1.r1.done` |
| 1:57:10 PM | b2 finished (a0ac814) | `RUN/jobs/b2.r1.done` |
| 1:57:28 PM | b3 finished (0c57371) | `RUN/jobs/b3.r1.done` |
| 1:56:41 to 2:00:49 PM | k1: 18 commands on b1 | `RUN/results/b1.r1.c*.txt` |
| 2:00:59 to 2:03:01 PM | k1 checker session, verdict pass | `RUN/jobs/k1.r1.done` |
| 2:01:08, 2:01:12 PM | k2, k3 checker sessions start (after their 18 commands) | logs |
| 2:03:06 to 2:03:09 PM | `stop-others`: k2, k3 killed; b2, b3 marked stopped | `RUN/jobs/b2.r1.stopped`, `b3.r1.stopped` |
| 2:03:11 to 2:06:11 PM | merge at 09ef91a, 18 checks on main | `RUN/logs/m.r1.a1.log`, `m.r1.done` |
| 2:06:15 to 2:07:54 PM | gallery, 4 of 4 | `RUN/jobs/g.r1.done` |
| 2:08:00 to 2:08:20 PM | report | `REPORT.md` |
| 2:08:30 to 2:46:23 PM | evaluator session (44df55d1), 3 questions | JSONL |

## Stopping the other builders

- Stopped at 2:03:09 PM: 6 min 46 s after b1 finished building, 8 s after k1 passed.
- b2 and b3 had each committed, marked themselves finished, exited 0 (1:57:23 PM, 1:57:44 PM) and passed 18 of 18 commands in their own self-check and in the run's checks (`RUN/results/b2.self.json`, `b2.r1.json`, `b3.self.json`, `b3.r1.json`).
- Spent before the stop: b2 $4.5477 / 1352 s, b3 $4.3163 / 1373.7 s.
- Saved: $0 and 0 s of builder work. Cut short: the k2 and k3 checker sessions (about 2 min each) and a judge comparison of three builds.
- The rule: others are stopped when the first build has passed its commands and its checker (`autopilot.py:701-703`, `:1075-1078`, `:1425-1427`; `agents/orchestrator.md:30`).
- Still checkable: commits a0ac814 and 0c57371 and branches `auto/1207-aa23/b2`, `b3` exist locally and on origin; the worktrees are removed.

## Checker k1

- Ran in a clean checkout (`RUN/checks/b1.r1.md` line 3). 17 Bash calls, 11 Reads: the diff stat, the sources, a live `scripts/generate.sh "grade 7 lab on cell membranes"`, `validate.mjs`, `flag.mjs`, its own Chromium screenshot of a CER fixture, `npm test`, a critic fixture run, curl of two MCPS PDFs (text extraction failed: no pdftotext or pypdf), a .docx XML check.
- Findings: 0 ("I found nothing that fails the build", line 50). Verdict: `verdict: pass` (line 74).
- Notes (lines 69-72): "CER rubric overflows on narrow screens"; "c17 teacher page not captured"; "Policy text not checked against the PDFs"; "Old files stay on a failed run".
- Acted on: none. Sent back: none (round 1, restarts 0).

## Checkers k2 and k3

- Started because `check <k>` starts for every finished build (`autopilot.py:1068-1069`); k2 made 26 tool calls, k3 28, before being killed with no `result` line.
- Tokens 736,730 and 808,420 are in the 20.9M; their dollars are not in the $13.91. Estimate scaled from k1 ($0.8913 per 1,007,511 tokens): $0.65 and $0.71, $1.36 together.

## Recomputed figures

- Dollars: 4.1588 + 4.5477 + 4.3163 + 0.8913 = 13.9141; reported $13.91. Match.
- Job tokens: b1 5,994,744 recomputed against 5,994,125 in `state.json` (gap 619); b2 6,070,501, b3 5,868,801, k1 1,007,511, k2 736,730, k3 808,420 match. Jobs total 20,486,088.
- Interactive tokens: reported 418,500 (20,904,588 minus the jobs); recomputed director 272,623 + orchestrator 171,165 = 443,788. Mismatch 25,288.
- Seconds: asking 815, waiting 25, working 1886, wall 2727 all match.
- Left out of the $13.91: the director, orchestrator and evaluator sessions (evaluator 317,193 tokens); k2 and k3; every `claude -p` call made by the live checks c13, c16, c17 (7 result sets), k1's live run and the 4 gallery runs. Left out of the wall time: gallery and report, 129 s.

## Process fixes

- "Start without me": happened. Waiting 25 s. The director still asked "Ready to start the unattended run?" at 1:33:58 PM.
- "Checks that don't depend on chance": partly. c5-c12 use fixtures and stand-ins; c13, c16, c17 call the model and passed 7 of 7 result sets.
- "Stop at first pass": happened, saved nothing.
- "reseed from the best": not exercised (one round).

## Gallery and checks

| Item | Input | Output |
|---|---|---|
| 1 (`RUN/gallery/1-p1..p4.png`) | `/mcps-assignment grade 7 lab on cell membranes` | lab, unit "Cellular Structure and Processes", 5 files |
| 2 (`2-p1,p2.png`) | `/mcps-assignment grade 6 worksheet on the water cycle` | worksheet, unit "Atmospheric Phenomenon" |
| 3 (`3-p1,p2.png`) | `/mcps-assignment grade 8 quiz on forces and motion` | teacher page, unit "Energy, Forces, and Motion" |
| 4 (`4-p1,p2.png`) | `/mcps-assignment grade 8 CER on why the Moon has phases` | unit "A Voyage through Space" |

Checks, 18 of 18 pass on main (`RUN/results/main.r1.json`); names are the `short` fields of `RUN/criteria.json`, c1 to c18.

## Top 5 wastes

1. Two discarded builds: $8.86 (b2 + b3), 64% of the reported dollars, 11.9M tokens; both passed 18 of 18.
2. The same 18 commands ran 7 times (3 self-checks, 3 run checks, once on main, 173 s), each with 3 uncounted live model calls.
3. About $1.36 of unreported spend on k2 and k3.
4. Steps in sequence after b1 finished: 6.6 min to the k1 verdict, 3 min of merge checks, 99 s gallery, report; about 12.5 min of the 31 min working time.
5. Asking: 815 s, 17 questions in 5 menus.

Not a waste: cache reads are 96% of builder tokens; the orchestrator session used 171K tokens.

## Against run 1206-ebd5

| | 1206-ebd5 | 1207-aa23 | Why |
|---|---|---|---|
| Dollars | 13.12 | 13.91 | each builder cost more ($4.16, $4.55, $4.32 against $3.45, $3.97, $3.00): 18 criteria against 13, and a self-check of 18 commands |
| Tokens | 18.55M | 20.90M | job tokens 16.1M to 20.5M; k2 and k3 add 1.55M; interactive fell 2.4M to 0.42M |
| Asking | 2100 s | 815 s | 5 menus against 7 |
| Waiting | 7260 s | 25 s | the orchestrator started at once instead of at 12 AM |
| Working | 1740 s | 1886 s | 18 criteria, three live checks |
| Wall | 11700 s | 2727 s | the waiting |

## Not shown in the run's report

- b2 and b3 also passed 18 of 18; the report says "2 stopped".
- The costs listed under "Recomputed figures" as left out.
- c17 teacher page not captured (k1 note).
- Policy numbers unverified: the IKA-RA PDF returned 404 for b2 and b3; PDF text extraction failed in b1, b2, k1.
- `pdftoppm` missing (b3, k3 logs).
- b1's `finish` refused 3 times (uncommitted package-lock.json, `--what` too long twice); hence the "Add package-lock.json" commit.
- The director's schedule call returned "Connection closed"; the orchestrator started anyway.
- `autopilot.py:1635` prints a DeprecationWarning during validation.
- No permission denials; no criterion weakened (`criteria_sha` equals `tried`).

## Proposed changes for the last screen

Ranked by the planner from the three research files; each is a proposal, none built.

1. Stop the other builders when the first build passes its commands, or wait for all and judge: today's rule saved $0 (`autopilot.py:1075-1078`).
2. Make builders differ (approach, model or effort per builder), or default to 1 builder: $8.86 went to two identical-brief builds (`autopilot.py:643-648`).
3. A person approves the merge, or main is protected by a branch rule: Anthropic best-practices "a person approving the merge" (`autopilot.py:771`).
4. Checks the builder cannot edit: freeze the files the checks call, add a fault patch that games a check (`autopilot.py:251-256`, `test/faults/`).
5. A default round cap and cost cap (`autopilot.py:11`, `:50`).
6. The report shows what it leaves out: killed checkers' dollars, live-check model calls, interactive sessions, stopped builds that had passed.
7. Checker notes go somewhere: the 4 notes of k1 were acted on by nobody.
8. Run each check command once per build (the builder's self-check result reused or the run's), and the gallery beside the checks on main.
9. Make the script's finding format match `checker.md:26` (`autopilot.py:679`); shorten the five descriptions to one clause.
10. Rate check strength when the checks are tried (`autopilot.py:1145`).
