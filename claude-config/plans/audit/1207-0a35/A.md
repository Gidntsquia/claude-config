<!-- REPORT A on autopilot run 1207-0a35: did each rebuilt part of autopilot do its job? Plain words; each claim's source is in a comment beside it (src:). Numbers from recompute.py and rerun.json. -->

<!-- part -->
# REPORT A - 1 of 11
## What this report covers
**Answer:** Every rebuilt part of autopilot ran in this run and did its job, with two weak spots: the "fixes" for two problems bent the sample data to fit a test, and one restart picked the wrong version to continue from.

You asked: "Review the autopilot run we just completed. I want you to investigate how well it went like last time."

The run built your MCPS science assignment creator, in a new folder, mcps-assignment-creator-3. It started 7 Dec at 8:25 PM ET and finished 8 Dec at 4:47 PM ET. <!-- src: state.json -->

How the run works, in brief:

- **Three builders** (AI sessions) each build their own version at the same time. Each was told to work a different way, so this report calls them the **Schema builder**, the **Template builder** and the **Test-first builder**. <!-- src: approaches/ -->
- After each round, a **checker** (a separate AI) runs the 18 pass/fail checks on each version, reads it, and writes extra tests the builders never see. <!-- src: criteria.json, checker-tests/ -->
- A **judge** (another AI) compares the versions that passed and keeps one. <!-- src: judge/ -->
- The work came in **3 phases**: the data, then the printable pages, then the driver that asks the AI to write the assignment. A phase takes one or more **rounds**; this run had 6 rounds, numbered 1 to 6 across the whole run. <!-- src: state.json -->

<!-- part -->
# REPORT A - 2 of 11
## Phases
**Answer:** Yes, the phases worked: the run went through all 3 phases in 6 rounds, and each phase started from the version kept in the phase before.

- **Phase 1, the data** (policy rules, science units, the word-limit validator): 1 round, $12.89. The judge kept the Schema builder's version. <!-- src: state.json -->
- **Phase 2, the pages** (student sheet, teacher page, Word files): rounds 2 to 4, $27.43. Kept: the Test-first builder's version. <!-- src: state.json -->
- **Phase 3, the driver**: rounds 5 and 6, $14.01. Kept: the Schema builder's version. <!-- src: state.json -->

At the start of phases 2 and 3 all three builders were reset to the kept version, so every phase built on one agreed base. <!-- src: state.json, autopilot.py:1683-1689 -->

No builder was stopped early: all 18 builder sessions ran to the end. <!-- src: jobs/ -->

One round was partly wasted. In round 5 the Schema and Template builders' versions failed the most basic check, "Tests pass": one of their own tests crashed. Their checkers therefore never looked at them, and those two builder sessions ($3.71) produced nothing that was used. <!-- src: results/b1.r5.json, results/b1.r5.c1.txt -->

<!-- part -->
# REPORT A - 3 of 11
## Problems found and sent back (1 of 2)
**Answer:** The checkers found 3 real problems and all 3 were marked fixed, but 2 of the fixes changed the sample data to fit the test rather than fixing the code.

**Problem 1:** the validator is meant to reject any field over its word limit, but it let an over-long rubric cell through. <!-- src: findings/b1.r2.json -->

**Problem 2:** the AI-wording flagger missed some tells of AI writing, such as an em dash and an emoji. <!-- src: findings/b1.r2.json -->

Both came from tests the phase 1 checkers had written. In round 2 the tests failed on all three versions, and both problems were sent back to all three builders in rounds 3 and 4. <!-- src: results/b1.r2.tests.json, state.json -->

What the tests really tripped on: they expected each rubric row to hold three levels ("meets", "partly", "not yet"), and the builds stored rubrics another way. The Template builder said so: the tests failed "only because" of how they named the rubric cells. <!-- src: ASSUMED.md -->

The fix that was kept (Test-first builder, round 4) reshaped the rubric data and its rules to match the tests. It did not change the validator's code. So the tests now pass, but the validator itself was never made stricter. <!-- src: cc57060 -->

<!-- part -->
# REPORT A - 4 of 11
## Problems found and sent back (2 of 2)
**Answer:** The checkers found 3 real problems and all 3 were marked fixed, but 2 of the fixes changed the sample data to fit the test rather than fixing the code.

**Problem 3:** when the AI critic flagged AI-sounding wording, the driver dropped the flag without a word and still wrote the files. The checker found this by reading the Test-first builder's version in round 5. <!-- src: findings/b3.r5.json -->

It was sent to all three builders in round 6. Each fixed the driver; the judge kept the Schema builder's fix, which changed the driver, its test and the README. All three checkers then marked it fixed. This one is a real fix to the code. <!-- src: findings/b3.r5.md, f39161f, findings/b1.r6.json -->

Not sent back:

- 2 tests that failed on the Test-first builder's round 3 version, because that version was not picked to continue. <!-- src: findings/b3.r3.json -->
- 6 notes the checkers wrote about versions the judge set aside. <!-- src: findings/b3.r1.json, findings/b2.r6.json -->

Today, on the kept version, the tests for all three problems pass (see "Re-run today"). <!-- src: rerun.json -->

<!-- part -->
# REPORT A - 5 of 11
## The checkers' hidden tests
**Answer:** The checkers wrote 54 tests the builders could not see; 45 of them ran during the run, and 9 never ran because they were written in the last round.

Each checker may write test files. From the next round on, the script runs every earlier test on every version. <!-- src: autopilot.py:479-508 -->

- Written: 12 in phase 1, 29 in phase 2, 13 in phase 3. <!-- src: checker-tests/ -->
- Tests run on each version: 12 in round 2, then 25, 33, 41, and 45 in round 6. <!-- src: results/b1.r6.tests.json -->
- 9 tests were written at 4:45 PM ET in round 6, after the last versions were built. Nothing ran them. <!-- src: checker-tests/p3 -->

Four tests failed during the run:

- Two became Problems 1 and 2. <!-- src: results/b1.r3.tests.json -->
- Two failed on the Test-first builder's round 3 version, right after it reshaped the rubric. They were dropped when that version was not picked. <!-- src: findings/b3.r3.json -->

After rounds 4 and 6, every version passed every test that ran. None of the 54 tests calls the AI model, so they give the same result every time. <!-- src: results/b3.r4.tests.json, results/b1.r6.tests.json, checker-tests/ -->

The "protected folder" (files copied over each version so builders cannot edit them) was never filled: the run has none. <!-- src: state.json -->

<!-- part -->
# REPORT A - 6 of 11
## Restarting from the best version
**Answer:** When no version came through a round cleanly, all builders restarted from the best one. That happened 3 times, and once it picked a version that had not fixed the problems over one that had.

The rule: most checks passed wins; then fewest open problems; a tie goes to the Schema builder, then the Template builder. <!-- src: autopilot.py:1632-1665 -->

- **Round 3** started from the Schema builder's round 2 version. All three were tied. <!-- src: state.json, results/b1.r2.tests.json -->
- **Round 4** started from the Schema builder's round 3 version. It tied with the Test-first version at 23 of 25 tests, so the tie rule chose it. But only the Test-first builder had fixed Problems 1 and 2; the Schema builder had just answered them in writing. Round 4 had to make the same fix again. <!-- src: state.json, results/b3.r3.tests.json, findings/b3.r3.json -->
- **Round 6** started from the Test-first builder's round 5 version, the only one that passed all 18 checks. <!-- src: state.json, results/b3.r5.json -->

Cost of the bad pick: round 3 spent $9.97, and none of its fixes to the problems was kept. One smaller change from it did survive: the student sheet now refuses points and due dates. <!-- src: 3900bad -->

<!-- part -->
# REPORT A - 7 of 11
## The judge
**Answer:** The judge ran 3 times and picked sensibly, but after the restarts the three versions were nearly identical, so by the end it was choosing on small details.

- **Round 1:** Schema against Template; kept Schema, because it keeps the assignment layout and word limits in one file that the pages and the AI prompt can both reuse. <!-- src: judge/r1, logs/j.r1.a1.log -->
- **Round 4:** all three; kept Test-first. The judge wrote: "All three builds share nearly all their code, so the tests decided it." <!-- src: judge/r4, logs/j.r4.a3.log -->
- **Round 6:** Schema against Test-first; kept Schema. The judge wrote: "The two builds differ only in how they handle a critic finding that points at the wrong field." <!-- src: JUDGE.md -->

The round 4 judging took 3 tries: the first two stopped at once on your 5-hour usage limit. <!-- src: logs/j.r4.a2.log -->

Two versions were never judged, because their checkers left notes open: the Test-first version in round 1 and the Template version in round 6. <!-- src: findings/b3.r1.json, findings/b2.r6.json -->

The judge cost $1.01 in all, 2% of the run's $54.32. <!-- src: logs/ -->

<!-- part -->
# REPORT A - 8 of 11
## Three ways of working
**Answer:** The three builders really did start out working differently, but each restart put them back on the same code, and by round 6 their versions were almost the same.

- **Schema builder:** told to let "one JSON schema file" drive the validator, the AI's first-draft prompt and the page layout. The round 1 judge kept it for exactly that one file. <!-- src: approaches/b1.md, logs/j.r1.a1.log -->
- **Template builder:** told to keep "one HTML template file per assignment type" holding all fixed wording. By round 5 it had given up its own Word-file library and used the Test-first builder's hand-written Word writer instead. <!-- src: approaches/b2.md, ASSUMED.md -->
- **Test-first builder:** told to write the tests for each phase before the code. The round 4 judge kept it for its tests. <!-- src: approaches/b3.md, logs/j.r4.a3.log -->

In round 6 all three started from the same code and added 55, 42 and 52 lines. The judge called the results "almost the same line for line". <!-- src: f39161f, e5bc984, 261d31b, JUDGE.md -->

<!-- part -->
# REPORT A - 9 of 11
## Spending limits and the merge
**Answer:** No spending limit was reached, and the kept version was merged into your main branch at 5:34 PM ET on 8 Dec, after the report.

- Limit per AI session: $10 (the director suggested $6; you chose $10). <!-- src: state.json, autopilot.py:716 -->
- Limit of 3 rounds per phase. Phase 2 used all 3; its third round came out clean. <!-- src: state.json -->
- Most expensive session: the Template builder in round 3, $2.52 over 645 s. No session reached its limit. <!-- src: logs/b2.r3.a1.log -->
- There is no limit on the whole run, which cost $54.32. <!-- src: autopilot.py:716, logs/ -->

The report was written at 4:47 PM ET; the merge followed at 5:34 PM ET. The kept branch still exists. <!-- src: state.json, 69b395e, f39161f -->

The merge is only on your computer. On GitHub, main holds the Test-first builder's round 6 change, which that builder pushed itself at 4:41 PM ET. <!-- src: 261d31b, ASSUMED.md -->

Before the start, the director asked you 7 questions on 7 Dec: the project (8:06 PM), the phases (8:08), where to publish (8:08), the three ways of working (8:09), the session limit (8:09), the round limit (8:09), and whether to start (8:24 PM ET). <!-- src: director session log ~/.claude/projects/-home-jaxon-files-assistant-agent/ce0ed22f-848b-4b16-816e-9d0412581f1d.jsonl -->

<!-- part -->
# REPORT A - 10 of 11
## Re-run today
**Answer:** Everything passed again today: the tests for all 3 problems, all 54 hidden tests, and all 9 live AI runs.

I copied the kept version (branch auto/1207-0a35/kept) into a scratch folder on 8 Dec and ran: <!-- src: rerun.json -->

- Problem 1's test: pass. <!-- src: rerun.json -->
- Problem 2's test: pass. <!-- src: rerun.json -->
- Problem 3's test: pass. <!-- src: rerun.json -->
- The checkers' hidden tests: 54 of 54 passed, including the 9 that never ran during the run. They took 79 s. <!-- src: rerun.json -->

Three of the 18 checks ask the real AI to write an assignment, so their result can change from run to run. I ran each 3 times:

- "A live run makes a valid grade 7 lab": passed 3 of 3. <!-- src: rerun.json -->
- "A live worksheet has no AI-sounding prose": passed 3 of 3. <!-- src: rerun.json -->
- "A live CER writing task has no AI-sounding prose": passed 3 of 3. <!-- src: rerun.json -->

Each live run took 10 to 16 s. In 2 of the 9 (both CER tasks) the AI critic flagged wording once and the driver rewrote it before passing. <!-- src: rerun.json -->

Not repeated: a checker's own reading of the finished pages. <!-- src: rerun.py -->

<!-- part -->
# REPORT A - 11 of 11
## What the run's own report got wrong
**Answer:** The report autopilot wrote at the end has 7 errors or gaps.

1. It says the run worked for 20 h 21 min. 19 h 11 min of that was idle, waiting out your usage limit, and no line mentions the limit or the 2 failed starts. <!-- src: REPORT.md, state.json -->
2. "Judge: 3 runs" hides the 2 judge tries that failed. <!-- src: REPORT.md, logs/j.r4.a2.log -->
3. "On main: no" and "Merge: waiting for your yes" were written before the 5:34 PM ET merge, so they are out of date. <!-- src: REPORT.md, state.json -->
4. Nothing says that two round 5 versions were never checked. Its line that the Template version passed 18 of 18 is true of round 6 only. <!-- src: REPORT.md, results/b2.r5.json -->
5. It counts Problems 1 and 2 as fixed, though the data was changed to fit the tests. <!-- src: REPORT.md, cc57060 -->
6. Nothing says 9 hidden tests never ran. <!-- src: REPORT.md, checker-tests/p3 -->
7. Nothing says a builder pushed to your public GitHub main, or that GitHub's default branch now points at the Template builder's branch. <!-- src: ASSUMED.md, 261d31b -->
