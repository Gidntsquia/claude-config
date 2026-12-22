# Run 1207-0a35, as found (researcher, 2026-12-08, 5:46 PM ET)

R = `/home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35`. All times ET. r1..r6 are the script's global
round numbers: phase 1 is r1, phase 2 is r2–r4, phase 3 is r5–r6. Not re-run by the researcher: any check or test.

## Timeline

- Created 12-07 8:08:17 PM, started 8:25:04, launched 8:25:28.
- P1 r1: builders 8:25:28; b2 done 8:31:52, b3 8:32:36, b1 8:32:40. Checkers k1–k3 8:32:43–8:37:40. Judge 8:37:47–8:38:06.
- P2 r2: seed 8:38:10; builders done 8:42:44–8:43:33; checkers 8:43:37–8:48:16.
- P2 r3: seed 8:48:22; b1 done 8:53:15, b3 8:54:27, b2 8:59:06; checkers 8:59:13–9:04:18.
- P2 r4: seed 9:04:23; builders done 9:06:32–9:07:24; checkers 9:07:28–9:13:01.
- Judge j.r4 attempt 1 at 9:13:13 and attempt 2 at 9:13:19 both got 429 "hit your 5-hour limit · resets 10:50pm". These
  are the 2 restarts (state `restarted {"j.r4":2}`).
- Nothing ran from 9:13:19 PM to 12-08 4:23:56 PM: 19 h 11 min idle, 17.5 h of it after the limit reset. j.r4 attempt 3
  ran 4:23:56–4:24:13.
- P3 r5: seed 4:24:15; builders 4:24:17; b2 done 4:32:42, b3 4:33:29, b1 4:33:53. k3 ran 4:34:00–4:38:44. k1 and k2
  started no session: their builds failed c1.
- P3 r6: seed 4:38:48; builders done 4:41:13–4:41:24; checkers 4:41:30–4:45:47; judge 4:45:53–4:46:08.
- Finished 4:46:14, gallery 4:46:16–4:47:16, report 4:47:19, evaluator 4:47:35, merge 5:33–5:34:30 PM.
- No builder failed or stalled.
- The report's "Working: 20 h 21 min" is finished minus launched and includes the 19.2 h idle; real work was about
  70 min (47.9 + 22.3).

Sources: `R/state.json`, `R/jobs/*.pid|.done` mtimes, `R/logs/j.r4.a2.log`.

## Checks and keep rule per round

- r1: all three 6/6. b3 had 2 `note:` lines, so not clean. Judge chose b1 over b2.
- r2: all 11/11 checks and 10/12 tests (p1/caps-per-field.sh, p1/flagger-other-tells.sh failed). No clean build; reseed
  from b1 (tie, lowest k).
- r3: b1 and b2 still had the same 2 tests failing. b3 fixed them but failed p2/teacher-box-docx-and-rubric.sh and
  p2/word-files-match-pages.sh. Tie on 23/25; b1 taken by lowest k, although b3 had fixed the carried findings.
- r4: all three clean, 11/11 and 33/33. Judge kept b3 ("tests decided it").
- r5: b1 and b2 failed c1 (17/18). b3 passed 18/18 with a finding; no clean build; reseed from b3.
- r6: all 18/18 and 45/45. b2 had 2 notes, so not clean. Judge chose b1 over b3.

Sources: `R/results/b*.r*.json`, `*.tests.json`, `R/findings/*.json`, `R/judge/r1|r4|r6`.

## The 3 findings

- F1 "Validator rejects a field one word over its own cap…", detail "accepted: rubric[1].levels[2]". Found in r2 on all
  three builds: phase-1 checker test `p1/caps-per-field.sh` failing.
- F2 "Flagger catches an em dash…", detail "2 AI tells found". Same round and builds: `p1/flagger-other-tells.sh`.
- Both sent back as `carried` in r3 and r4 (`state.json`, `findings/b*.r2.md`). In r3, b3 marked them fixed by changing
  the rubric shape to fit the test; b2 argued in ANSWERS.md that the test was wrong; b1 (3900bad) answered in ANSWERS.md
  and stayed open. In r4 all three are `fixed`. The kept fix is cc57060, which changes fixtures and schema to
  `{criterion, levels[3]}`: the data was changed to fit the test, not the validator.
- F3 "Critic findings silently dropped, files still written": checker k3's own finding on b3 in r5. Sent back via
  `findings/b3.r5.md`. All three r6 builders changed the driver: f39161f (b1, kept), e5bc984 (b2), 261d31b (b3). The r6
  checkers marked it `fixed`.
- Re-test commands, from the top of a checkout of `auto/1207-0a35/kept`:
  `AUTOPILOT_RUN_DIR=R bash R/checker-tests/p1/caps-per-field.sh`, `…/p1/flagger-other-tells.sh`,
  `…/p3/critic-finding-is-never-dropped.sh`.

Sources: `R/state.json` rounds[2..5].carried, `R/findings/b*.r3.json|r4|r6`, `git show --stat 3900bad cc57060`,
`R/ASSUMED.md` 8:54 and 8:58 PM lines.

## Checker tests

- Files: p1 12, p2 29, p3 13 (54). Run as `bash <file>` from the top of a clean checkout with `AUTOPILOT_RUN_DIR`, only
  files older than the round (autopilot.py:479–508).
- Tests run per round: r2 12, r3 25, r4 33, r5 41, r6 45. The 9 p3 files written at 4:45 PM (r6) never ran on any build.
- Failures: 2 tests in r2 and r3 (F1, F2). 2 p2 tests failed on b3 in r3, recorded as `test` findings; b3 was not
  chosen, so they were never carried.
- None needs a model call: every generate.sh test sets `MCPS_GENERATE_CMD` and `MCPS_CRITIC_CMD` stubs.

## Protected folder

`R/protected/` does not exist; nothing was copied.

## Judge

3 runs. r1: b1 against b2, kept b1 (one schema file; catches three-adjective lists). r4: b1, b2, b3, kept b3 (strictest
rubric tests, 66 tests pass, smallest change). r6: b1 against b3, kept b1 (when the critic names the wrong field, b1
moves the quote to the field that holds it; b3 is 5 lines shorter). j.r4 took 3 attempts; 2 were 429s. `R/JUDGE.md`
holds phase 3 only.

## Reseed

Seeds: r2 6bab7f3 (b1), r3 82a5fdf (b1), r4 3900bad (b1), r5 cc57060 (b3), r6 05be04b (b3). Final branches b1, b2, b3
each have exactly one commit after 05be04b. Main's history is linear through every seed. Earlier per-round branch tips
no longer exist.

## Approaches

b1 "Schema-driven", hand-written docx. b2 "Template-first", `docx` npm; by r5 b2 "kept b3's hand-written .docx writer
instead" (ASSUMED 4:30 PM). b3 "Test-first"; judge r4 picked it for its tests. After reseeding the builds converge: the
r4 judge says "share nearly all their code"; JUDGE.md says "almost the same line for line". r6 diffs: 55, 42, 52 lines.

## Caps

Session cap $10 (director offered $6; the user chose $10). Round cap 3; phase 2 used 3 rounds, r4 was clean. Most
expensive session $2.52; none hit the cap.

## Recomputed figures

- Dollars: 41 result lines, $54.3236; reported $54.32. Every job's dollars and tokens equal `state.json`.
- Tokens: jobs 37,717,610 plus interactive 845,462 = 38,563,072, as reported. Director session 395,187; the
  orchestrator's session file was not located.
- Times: asking 1006 s, waiting 24 s (reported 23), working 73,246 s, wall 74,277 s. Working includes 69,037 s idle.
- No result line: k1.r5 and k2.r5 started no session. j.r4.a2 has a result line at $0 (429). g.r6 (gallery) and m.r6
  (merge checks) made live model calls, unpriced.
- By kind: builders $24.21, checkers $29.11, judge $1.01.
- By round: phase 1 $12.89; phase 2 $27.43 (r2 $9.67, r3 $9.97, r4 $7.79); phase 3 $14.01 (r5 $7.46, r6 $6.54).
- Most expensive session: b2.r3, $2.52, 645 s, 4.15M tokens.

Method: `plans/audit/1207-aa23/recompute.py`, over `R/logs/*.log` and `R/state.json`.

## Criteria

18. Call the model (phase 3, `bash scripts/generate.sh "<request>" out/live-*`, no stub): c13 "Live run makes a valid
grade 7 lab", c16 "Live worksheet has no AI prose", c17 "Live CER task has no AI prose". Network, no model: c18 (gh repo
view, phase 3). No model: phase 1 c1, c3, c4, c5, c6, c7; phase 2 c8, c9, c10, c14, c15; phase 3 c2, c11, c12.

## Gallery

4 items in `R/gallery/`: lab on cell membranes (1-p1..p3.png), worksheet water cycle (2-p1..p3), quiz forces (3-p1..p3),
CER Moon (4-p1..p2), each with `<n>.run.txt`. Run 1207-aa23 has the same 4 inputs under
`/home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/gallery/`.

## Merge state

Merged: main = 69b395e "merge b1"; kept f39161f is an ancestor (`merged_at` 5:34 PM 12-08). Local branches
auto/1207-0a35/b1, b2, b3, kept. origin/main = 261d31b, b3's commit, pushed by builder b3 at 4:41 PM; origin/HEAD points
to auto/1207-0a35/b2; the merge is not pushed. Worktree folder
`~/.claude/autopilot/wt/mcps-assignment-creator-3-1207-0a35` exists, empty.

## Director menus

8:06 PM Project; 8:08 Phases, Publish to; 8:09 Approaches, Session cap, Rounds; 8:24 Start
(`~/.claude/projects/-home-jaxon-files-assistant-agent/ce0ed22f-848b-4b16-816e-9d0412581f1d.jsonl`).

## Assumptions

`R/ASSUMED.md`: 26 lines, all by builders. Topics: no homework minute limit; NGSS code typos fixed (b2); assignment type
to grading category (b1, b3); not pushing in phase 1; rubric shape changed to fit the tests (b3, 8:54 PM) and b2
declining it (8:58 PM); points and due dates refused (b2); 'explore' kept out of the tells list; pushes to the public
repo; b3 pushed to origin main (4:41 PM); one refused sed command (b1, 4:34 PM).

## Top 5 wastes

1. 19 h 11 min idle after the judge's 429; nothing retried after the 10:50 PM reset.
2. Phase 2's r3, $9.97, fixed nothing that was kept: lowest-k tie-breaking took b1, findings open, over b3, which had
   fixed them.
3. Checkers are 54% of cost ($29.11), about $1.5–2.1 each even where the builder spent $0.46.
4. r5 builders b1 and b2 ($3.71) were never checked, because of c1.
5. 9 checker tests written in the final round never ran.

Left out of the reported cost: the director, orchestrator and evaluator sessions; about 37 live generate.sh runs
(c13, c16, c17 on checked builds, self-checks, try and main runs, 4 gallery items); the 2 failed judge attempts.

## Why 3.6 times the cost

6 rounds of 3 builders plus 3 checkers ($6.5–$12.9 a round) against 1 round in 1207-aa23. Phase 2 needed r3 and r4
because two phase-1 checker tests assumed a rubric shape `rubric[i].levels[j]` the builds did not use; r3's b3 changed
the shape and broke 2 p2 tests; r4's builders started from b1's seed and redid the change (cc57060). Phase 3 needed r6
because r5's b1 and b2 failed c1 (EPIPE on `echo []`, `test/generate.test.mjs:132–135`) and k3 found F3 on b3; r6 fixed
F3 from b3's seed with one small commit each. Sources: `R/results/b1.r5.c1.txt`, `R/checks/b1.r5.md`,
`R/findings/b3.r5.md`.

## What the report does not show or shows wrongly

- Working "20 h 21 min" counts 19.2 h idle; no line for the 429 or the 2 restarts.
- "Judge: 3 runs" hides 2 failed attempts.
- Screen 2 "On main: no" and screen 10 "Merge: waiting for your yes" were written before the merge of 5:34 PM.
- No line shows that k1 and k2 never checked b1 and b2 in r5; "set aside b2: 18 of 18" holds for r6 only.
- F1 and F2 are "fixed" by fixtures and schema changed to fit the tests.
- 9 checker tests never ran.
- Builder b3 pushed to the public origin/main; b2's branch became origin/HEAD.

Sources: `R/REPORT.md` comments 2, 9, 10; `R/state.json` merged_at, restarted; `R/ASSUMED.md` 4:41 PM;
`git rev-parse origin/main`.
