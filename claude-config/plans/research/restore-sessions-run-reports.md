# restore-sessions: the 29 run folders in ~/.cache/restore-sessions, Oct 15 to Dec 20 2026

Answers: how many sessions each restore found, reopened and skipped; every FAIL line by kind; which FAILs were false; what the text in the input box was; how long a restore takes and where the time goes; the user's corrections per run.

Researched 2026-12-20, 1:26 PM ET. All 29 folders are the user's own runs on tmux sessions 0 and 1; none is a test.

## Run table

Columns: folder | start ET | length to report | sessions found | plan rows (pets and claudes) | resumes sent | rows skipped | PASS/FAIL.

| Folder | Start | Length | Found | Plan | Resumed | Skipped | PASS/FAIL |
|---|---|---|---|---|---|---|---|
| 20261015-184444 | Oct 15 6:44 PM | 55 s | 1 | 2 | 1 | 18 | 2/0 |
| 20261015-184911-brawl | Oct 15 6:49 PM | 20 s | 1 | 2 | 1 | 0 | 1/1 |
| 20261024-002738 | Oct 24 12:27 AM | 216 s | 28 | 15 | 11 | 110 | 7/8 |
| 20261024-071343 | Oct 24 7:13 AM | 206 s | 29 | 11 | 8 | 21 | 10/1 |
| 20261028-003630 | Oct 28 12:36 AM | 154 s | 10 | 10 | 7 | 95 | 9/1 |
| 20261029-000428 | Oct 29 12:04 AM | 83 s | 7 | 9 | 6 | 8 | 9/0 |
| 20261029-171330 | Oct 29 5:13 PM | 200 s | 13 | 13 | 9 | 15 | 12/1 |
| 20261030-232916 | Oct 30 11:29 PM | 64 s | 39 | 11 | 8 | 45 | 10/1 |
| 20261101-215916 | Nov 1 9:59 PM | 317 s | 97 | 9 | 6 | 91 | 8/1 |
| 20261102-044411 | Nov 2 4:44 AM | 75 s | 28 | 11 | 8 | 29 | 10/1 |
| 20261103-025439 | Nov 3 2:54 AM | 148 s | 14 | 10 | 7 | 16 | 8/2 |
| 20261103-191808 | Nov 3 7:18 PM | 58 s | 13 | 6 | 4 | 19 | 5/1 |
| 20261105-041923 | Nov 5 4:19 AM | 49 s | 12 | 5 | 3 | 22 | no check ran |
| 20261105-232821 | Nov 5 11:28 PM | 136 s | 148 | 3 | 2 | 150 | 3/0 |
| 20261106-183739 | Nov 6 6:37 PM | 22 s | 3 | 5 | 3 | 7 | no check ran |
| 20261116-233453 | Nov 16 11:34 PM | 193 s | 9 | 7 | 5 | 32 | 7/0 |
| 20261117-125816 | Nov 17 12:58 PM | 182 s | 280 | 9 | 6 | 274 | 9/0 |
| 20261206-233857 | Dec 6 11:38 PM | 50 s | 7 | 5 | 3 | 6 | 4/1 |
| 20261208-162230 | Dec 8 4:22 PM | 84 s | 3 | 3 | 2 | 100 | 3/0 |
| 20261208-235214 | Dec 8 11:52 PM | 161 s | 4 | 2 | 1 | 17 | 2/0 |
| 20261208-235814 | Dec 8 11:58 PM | 20 s | 4 | 2 | 1 | 17 | 2/0 |
| 20261209-085232 | Dec 9 8:52 AM | 138 s | 20 | 3 | 2 | 20 | 1/2 |
| 20261211-090135 | Dec 11 9:01 AM | 204 s | 7 | 10 | 7 | 18 | 9/1 |
| 20261212-203042 | Dec 12 8:30 PM | 90 s | 3 | 5 | 3 | 12 | 4/1 |
| 20261213-225757 | Dec 13 10:57 PM | 142 s | 3 | 3 | 2 | 5 | 1/2 |
| 20261214-232845 | Dec 14 11:28 PM | 65 s | 6 | 5 | 3 | 8 | 5/0 |
| 20261217-162425 | Dec 17 4:24 PM | 35 s | 3 | 4 | 3 | 11 | 4/0 |
| 20261219-234410 | Dec 19 11:44 PM | 82 s | 3 | 4 | 3 | 14 | 4/0 |
| 20261220-125906 | Dec 20 12:59 PM | 78 s | 20 | 4 | 3 | 17 | 4/0 |

Skipped rows run from 0 to 274 a run, 17 in the median December run, against 1 to 3 sessions resumed. Every report has the sections: Panes after the run, Checks, Not reopened, Stopped mid-task, Agent or model differs from the transcript.

## FAIL lines by kind (25 lines in 15 runs; 0 WARNING lines)

- Input box not empty, 9 in 8 runs: `'❯ The'` (20261015-184911-brawl), `'❯ Cont'` (20261028-003630), `'❯ Continue working. Your work is stealing focus from my deadlock game; instead, make sure'` (20261029-171330), `'❯ Cp'` (20261101-215916), `'❯ Continue work on this'` (20261103-025439), `'❯ Continue'` (20261206-233857), `'❯ /'` and `'❯ Press up to edit queued messages'` (20261209-085232), `'❯ 1. Resume from summary (instant, recommended)'` (20261212-203042).
- No Claude prompt, 7 in 5 runs: `(pane runs claude)` twice in 20261024-002738; `(pane runs bash)` in 20261102-044411, 20261103-025439, 20261211-090135 and twice in 20261213-225757.
- `mode: expected auto, shows default`, 7 in 2 runs (6 in 20261024-002738, 1 in 20261212-203042).
- Agent label mismatch, 5 in 5 runs, for example `agent: expected worker: pogo-gbl-team-generator, shows worker`.
- `'claude --resume' appears 2 times on the shell screen`, 2 runs; `more input after the resume line: ' claude --agent worker "."'`, 1 run; `pet squid: pane runs bash`, 1 run.
- Model mismatch, missing pane, window not opened: 0 FAIL lines.

## What the text in the box was

- The captures hold no colour codes, so a grey suggestion cannot be told from typed text.
- `Continue` (Dec 6), `/` and `Press up to edit queued messages` (Dec 9): the user typing or queueing while the check ran; the capture shows `Compacting conversation…` or the slash menu.
- `1. Resume from summary (instant, recommended)` (Dec 12): Claude Code's dialog "This session is 6h 3m old and 161.3k tokens… 1. Resume from summary 2. Resume full session as-is 3. Don't ask again". The session was blocked on it, which is also why that line reads agent (none) and mode default.
- `The`, `Cont`, `Cp`: short stubs under an idle prompt; a suggestion being drawn or stray keys, unproven.

## Which FAILs were false

- Every FAIL false in 6 of the 15 failing runs: 20261015-184911-brawl, 20261024-071343, 20261029-171330, 20261101-215916, 20261206-233857, 20261209-085232.
- 3 more where the pane held a working Claude started by a run-agent hand-off, reported as `pane runs bash`: 20261103-025439, 20261211-090135, 20261213-225757.
- Real failures: 20261102-044411 (claude exited), 20261028-003630 and 20261103-191808 (the resume exited and `claude --agent worker` started in its place), 20261030-232916 (the pet's first key lost), 20261212-203042 (blocked on the dialog).
- By month: 6 of 8 October runs had a FAIL, 4 of 9 in November, 5 of 12 in December; the last four runs passed.

## Corrections the user made

- `fixes.txt` is non-empty in 8 runs: drops on Oct 24, Nov 5, Nov 16, Nov 17, Dec 8; keeps on Dec 8 (`keep ddbf20c1`), Dec 9 (`keep 0fb9ad9b`), Dec 13 (`keep 55fd39c3`).
- Two second runs within 15 minutes, both to bring back a session a skip rule had dropped: 20261015-184911-brawl ("ended earlier") and 20261208-235814 ("test/temporary folder (plans/ in its path)").

## Where the time goes

- Median 84 s from start to report, range 20 to 317 s.
- Finding: 2 to 7 s usually; 160 s with 97 candidates (Nov 1), 116 s with 280 (Nov 17).
- The plan shown and the wait for the user's answer: the largest part, median about 50 s, over 100 s in 8 runs. A corrected plan adds 41 to 127 s.
- Opening panes and typing: 0 to 30 s. The fixed wait before the check: 12 to 37 s. Writing the check: 0 to 9 s.

## The last run, 20261220-125906 (current code)

- 20 candidates: 6 in scratch folders that no longer exist, 7 headless e2e runs, 1 earlier restore run, 2 "older session", 4 chosen.
- Plan written 12:59:11 PM; first tmux action 1:00:10 PM after 59 s waiting on the answer; keys done 1:00:11; captures 1:00:23; report 1:00:24. 4 PASS.
- The restoring session's pane was moved from 0:1.1 to 0:1.5 by the pet swap, making a 5th pane.
- plan.tsv's mode field is empty for 7a1ac4e5 while its PASS line says "mode auto".
