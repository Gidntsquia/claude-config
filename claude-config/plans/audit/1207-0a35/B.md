<!-- REPORT B on autopilot run 1207-0a35: last audit's six questions asked again, each answer with last run 1207-aa23's answer in brackets. Plain words; each claim's source in a comment beside it (src:); outside pages named by title with the date they were read. Numbers from recompute.py. -->

<!-- part -->
# REPORT B - 1 of 27
## Did the run meet its aims? (1 of 3)
**Answer:** Partly, the same as last time. It did what it was built to do without you, but it cost 3.9 times as much as the last run.

This report asks the last review's six questions again, about this run. "Last time" means the previous run, which built the same app in one round on 7 Dec. REPORT A explains the builders, checkers, judge, phases and rounds. <!-- src: recompute.py -->

This run against last time, recounted from the run's own logs:

- **Cost:** $54.32 (last time $13.91), 3.9 times as much. <!-- src: recompute.py, logs/ -->
- **AI tokens used:** 38.98 million (last time 20.93 million). <!-- src: recompute.py -->
- **Time spent asking you questions:** 1,006 s, about 17 min (last time 815 s). The director asked 7 questions this time, 5 last time. <!-- src: recompute.py, director session log -->
- **Time waiting before the start:** 23 s (last time 25 s). <!-- src: recompute.py -->
- **Time working:** 73,246 s, which is 20 h 21 min (last time 1,886 s). But 19 h 11 min of it was idle: the judge hit your 5-hour usage limit at 9:13 PM ET, and nothing ran again until 4:23 PM ET the next day. Real work was about 70 min. <!-- src: recompute.py, logs/j.r4.a2.log -->
- **Start to finish:** 74,277 s (last time 2,727 s). <!-- src: recompute.py -->

<!-- part -->
# REPORT B - 2 of 27
## Did the run meet its aims? (2 of 3)
**Answer:** Partly, the same as last time. It did what it was built to do without you, but it cost 3.9 times as much as the last run.

Where the run's own report differs from my recount:

- **Mismatch:** it gives last time's cost as $15.05; the logs add up to $13.91. The $1.14 gap is its estimate for 2 checkers that were stopped. Against $15.05 this run cost 3.6 times as much. <!-- src: recompute.py -->
- **Mismatch:** it gives 38,563,072 tokens; I count 38,978,066. <!-- src: recompute.py -->
- **Mismatch:** for the director and orchestrator sessions it gives 845,462 tokens; I count 1,260,456. It missed the director session (395,187 tokens), which is filed under another project. <!-- src: recompute.py -->
- **Mismatch:** it gives last time's tokens as 20.90 million; I count 20.93 million. <!-- src: recompute.py -->
- **Mismatch:** for last time it gives 20,904,588 tokens; I count 20,929,876. <!-- src: recompute.py -->
- **Mismatch:** for last time's director and orchestrator it gives 418,500 tokens; I count 443,788. <!-- src: recompute.py -->

<!-- part -->
# REPORT B - 3 of 27
## Did the run meet its aims? (3 of 3)
**Answer:** Partly, the same as last time. It did what it was built to do without you, but it cost 3.9 times as much as the last run.

Why it cost so much more:

- It ran 6 rounds, each with 3 builders and 3 checkers, against 1 round last time. A round cost $6.54 to $12.89. <!-- src: state.json, logs/ -->
- Phase 2 needed 3 rounds because two hidden tests expected a rubric layout the versions did not use, and the first attempt to change it broke two newer tests. <!-- src: ASSUMED.md, findings/b3.r3.json -->
- Phase 3 needed a second round because two versions failed the "Tests pass" check and the checker found a real problem in the third. <!-- src: results/b1.r5.c1.txt, findings/b3.r5.md -->

The aims of the redesign, one by one:

- **Start without you:** done. After your last answer it started on its own, 23 s later. <!-- src: state.json -->
- **Checks that give the same answer every time:** partly. 3 of the 18 checks ask the real AI to write an assignment, so they can vary. Today each of the 3 passed 3 times out of 3. <!-- src: criteria.json, rerun.json -->
- **No more stopping at the first version that passes:** done; that rule is gone, and every builder now finishes. <!-- src: autopilot.py:1294 -->
- **Restart from the best version when no version is clean:** done, 3 times (last time this never came up). <!-- src: state.json -->

<!-- part -->
# REPORT B - 4 of 27
## Is the app good? (1 of 2)
**Answer:** That is for you to judge from the gallery; the kept version passed all 18 checks.

At the end, autopilot ran the finished skill on 4 sample requests, the same 4 as last time, and saved the results as pictures. <!-- src: gallery/ -->

Gallery folder: /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/gallery (last time's: /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/gallery)

1. Request: a grade 7 lab on cell membranes. Result: a lab for the unit Cellular Structure and Processes, standard MS-LS1-2, 5 files. Pictures 1-p1.png to 1-p3.png. <!-- src: gallery/1.run.txt -->
2. Request: a grade 6 worksheet on the water cycle. Result: a worksheet for the unit Atmospheric Phenomenon, standard MS-ESS2-4, 5 files. Pictures 2-p1.png to 2-p3.png. <!-- src: gallery/2.run.txt -->
3. Request: a grade 8 quiz on forces and motion. Result: a quiz for the unit Energy, Forces, and Motion, standard MS-PS2-2, 5 files; the AI critic asked for one rewrite. Pictures 3-p1.png to 3-p3.png. <!-- src: gallery/3.run.txt -->
4. Request: a grade 8 CER task on why the Moon has phases. Result: a CER task for the unit A Voyage through Space, standard MS-ESS1-1, 5 files, one rewrite. Pictures 4-p1.png and 4-p2.png. <!-- src: gallery/4.run.txt -->

<!-- part -->
# REPORT B - 5 of 27
## Is the app good? (2 of 2)
**Answer:** That is for you to judge from the gallery; the kept version passed all 18 checks.

The 18 checks the kept version passed: <!-- src: results/b1.r6.json -->

1. Its tests pass
2. The skill and the critic agent files exist
3. MCPS policy rules are stored with their sources
4. Grade 6 to 8 science units carry their NGSS codes
5. Clean samples pass the validator and the flagger
6. The validator rejects an over-long field
7. The flagger catches AI-sounding wording
8. It makes HTML and Word files for all four types
9. The student sheet has no points or due date
10. The teacher page shows category, time, unit and standard
11. The driver writes all files when nothing is flagged
12. After 3 flagged rounds it stops with an error and no files
13. A live run makes a valid grade 7 lab
14. The lab sheet is printable and complete
15. The CER teacher page shows the key and the rubric
16. A live worksheet has no AI-sounding prose
17. A live CER task has no AI-sounding prose
18. The public GitHub repo exists

<!-- part -->
# REPORT B - 6 of 27
## Does it drop weak versions sensibly?
**Answer:** Yes. No builder is cut short any more, and each phase starts from the best version (last time: no; stopping builders early saved nothing).

- The old rule that stopped the other builders as soon as one version passed is gone. This run stopped no one early (last time it stopped 2), and all 18 builder sessions finished. <!-- src: autopilot.py:1294, jobs/ -->
- Phase 2 started from the Schema builder's phase 1 version; phase 3 from the Test-first builder's phase 2 version. <!-- src: state.json -->
- The judge set aside 4 versions: the Template one in round 1, the Schema and Template ones in round 4, the Test-first one in round 6. <!-- src: judge/ -->
- 2 more were set aside without judging, because their checkers left notes open. <!-- src: findings/b3.r1.json, findings/b2.r6.json -->
- 2 were never checked at all, in round 5, after failing "Tests pass"; they cost $3.71. <!-- src: results/b1.r5.json -->

More on this: REPORT A, "Phases".

<!-- part -->
# REPORT B - 7 of 27
## Do the checkers catch real problems?
**Answer:** Yes. They found 3 problems and sent them back to the builders (last time the send-back was never tested: there was nothing to send).

- 2 problems came from the checkers' hidden tests, 1 from a checker reading the code. All 3 were sent back and all 3 were marked fixed. <!-- src: findings/b1.r2.json, findings/b3.r5.json, state.json -->
- But 2 of the 3 were "fixed" by changing the sample data to fit the test. <!-- src: cc57060 -->
- The checkers ran 16 times, at $1.50 to $2.10 each: $29.11 in all, 54% of the $54.32. <!-- src: logs/ -->
- The checkers run on a different AI model from the builders. <!-- src: agents/checker.md:4 -->
- They wrote 54 hidden tests; 45 ran during the run. Today the tests for all 3 problems pass. <!-- src: checker-tests/, rerun.json -->

More on this: REPORT A, "Problems found and sent back" and "The checkers' hidden tests".

<!-- part -->
# REPORT B - 8 of 27
## Is there waste? (1 of 2)
**Answer:** Yes: 5 kinds of waste in this run and 6 built into the design (last time: yes, 5).

In this run:

1. 19 h 11 min sat idle after the judge hit your usage limit. The limit reset at 10:50 PM ET, but nothing tried again until 4:23 PM ET the next day. <!-- src: logs/j.r4.a2.log -->
2. Round 3 spent $9.97 and none of its fixes was kept, because a tie rule picked the version that had not fixed the problems. <!-- src: findings/b3.r3.json -->
3. Checkers are 54% of the cost ($29.11), about the same per version even when the builder changed little and spent $0.46. <!-- src: logs/ -->
4. Two round 5 builders spent $3.71 on versions nobody checked. <!-- src: results/b1.r5.json -->
5. 9 hidden tests were written and never run. <!-- src: checker-tests/p3 -->

Also spent, but missing from the $54.32:

- The director session (395,187 tokens), the orchestrator session (865,269 tokens) and the evaluator session (459,867 tokens). <!-- src: recompute.py -->
- The AI calls made by the 3 live checks each time they ran, and by the 4 gallery samples. <!-- src: criteria.json, gallery/1.run.txt -->
- The 2 judge tries that failed. <!-- src: logs/j.r4.a2.log -->

<!-- part -->
# REPORT B - 9 of 27
## Is there waste? (2 of 2)
**Answer:** Yes: 5 kinds of waste in this run and 6 built into the design (last time: yes, 5).

Built into the design:

1. Each version's checks run three times: by the builder, again on a clean copy, and again on main after the merge. The 3 live AI checks may each run up to 3 times on top. <!-- src: autopilot.py:1722, autopilot.py:826, autopilot.py:978, autopilot.py:424 -->
2. Each phase re-runs the checks of all earlier phases on every version. <!-- src: autopilot.py:821 -->
3. Each phase runs three full builder sessions and keeps one. <!-- src: autopilot.py:1685 -->
4. After a restart, three builders fix the same problems from the same code. <!-- src: autopilot.py:1650-1658 -->
5. A checker reads every version that passes the checks, even ones the judge then sets aside. <!-- src: autopilot.py:844-861 -->
6. The gallery makes its own copy and runs the samples again. <!-- src: autopilot.py:1032 -->

<!-- part -->
# REPORT B - 10 of 27
## Is the design sound? (1 of 3)
**Answer:** Partly, the same as last time. Most weak spots the last review found are repaired, but several steps can still pass without doing their job.

The six weak spots from the last review:

1. The judge rarely ran: **repaired.** It now runs whenever two or more versions pass. <!-- src: autopilot.py:1294, autopilot.py:1580 -->
2. The builders all worked the same way: **partly repaired.** Each gets its own way of working, but every phase and restart puts them back on the same code. <!-- src: autopilot.py:772, autopilot.py:1650 -->
3. The stop rule fired too late to save anything: **repaired** by removing it. <!-- src: autopilot.py:1294 -->
4. The checker only re-ran the builder's own checks: **partly repaired.** It now writes hidden tests, but a pass still rests on the same checks plus one AI reading. <!-- src: autopilot.py:827, autopilot.py:844-861 -->
5. A run had no end: **repaired** with a limit of 3 rounds per phase. <!-- src: autopilot.py:1627 -->
6. Restarting everyone from one version loses variety: **still so.** In round 6 the three versions differed by only 55, 42 and 52 added lines. <!-- src: autopilot.py:1650, f39161f, e5bc984, 261d31b -->

<!-- part -->
# REPORT B - 11 of 27
## Is the design sound? (2 of 3)
**Answer:** Partly, the same as last time. Most weak spots the last review found are repaired, but several steps can still pass without doing their job.

Seven steps can pass without doing their job:

1. The merge only checks that a report exists, so any session could merge without your yes. <!-- src: autopilot.py:1596 -->
2. Nothing makes a checker write tests, and tests written in the last phase never run. <!-- src: autopilot.py:485, autopilot.py:827 -->
3. The protected folder protects only what the director puts in it, and nothing checks those files are unchanged. <!-- src: autopilot.py:316-323 -->
4. The report always shows the spending limits as having come into play, because every session writes a limit file. <!-- src: autopilot.py:718, autopilot.py:2048 -->
5. The judge can be restarted any number of times. <!-- src: autopilot.py:946-948 -->
6. A round in which every version was dropped still uses up one of the phase's 3 rounds. <!-- src: autopilot.py:1653 -->
7. A builder busy in one long check (up to 30 min) can be killed as stuck after 15 quiet minutes. <!-- src: autopilot.py:583, autopilot.py:54 -->

<!-- part -->
# REPORT B - 12 of 27
## Is the design sound? (3 of 3)
**Answer:** Partly, the same as last time. Most weak spots the last review found are repaired, but several steps can still pass without doing their job.

Seven places where the AI sessions' written instructions and the script disagree:

1. The checker is told no builder sees its hidden tests, but the next builder is shown a failing test's output. <!-- src: agents/checker.md:66, autopilot.py:837-838 -->
2. The checker is told its tests run on every later version; tests from the last phase never run. <!-- src: agents/checker.md:66, autopilot.py:485 -->
3. Builders are told a checker runs the checks; the script runs them. <!-- src: agents/builder.md:12-13, autopilot.py:826 -->
4. The director is told protected files go into every clean copy; the gallery's copy gets none. <!-- src: agents/director.md:55-57, autopilot.py:1032 -->
5. The orchestrator calls 15 quiet minutes a stall; one check may run 30 min. <!-- src: agents/orchestrator.md:29, autopilot.py:583 -->
6. The orchestrator is told to drop a session after 2 restarts; the script only counts them. <!-- src: agents/orchestrator.md:46, autopilot.py:625 -->
7. The evaluator is told the merge is your call; the script only checks that the report exists. <!-- src: agents/evaluator.md:167-168, autopilot.py:1596 -->

Tests of autopilot itself: 5 quick and 50 longer ones, none using a real AI model. There are now 7 deliberately broken copies of the script to prove the tests catch breakage (last time none). <!-- src: test/quick/autopilot.bats, test/machine/, test/faults/autopilot/ -->

<!-- part -->
# REPORT B - 13 of 27
## Does it follow Anthropic's advice? (1 of 4)
**Answer:** Mostly. Of 14 design choices, 10 match Anthropic's published advice, 1 partly does, and 3 have no advice (last time: 8 matched, 2 went against it, 2 had none).

1. A director that splits the work into phases: **matches** (Effective harnesses for long-running agents; Claude Code best practices; read 2026-12-08). <!-- src: N A -->
2. Three builders at once: **partly.** Anthropic describes several tries at one task, but also says coding splits up poorly and multi-agent work uses about 15 times the tokens (Building effective agents; Multi-agent research system; read 2026-12-08). <!-- src: L M -->
3. A different way of working for each builder: **matches** (last time: went against it) (A harness for every task; read 2026-12-07). <!-- src: D -->
4. A separate copy of the code for each builder: **matches** (Claude Code worktrees; read 2026-12-08). <!-- src: Q -->
5. Checks on a clean copy: **matches** (Claude Code best practices; Building a C compiler; read 2026-12-08). <!-- src: A R -->
6. Checker on a different AI model: **no advice** (Claude Code best practices; read 2026-12-08). <!-- src: A -->
7. Tests the builders cannot see: **matches** (Writing tools for agents; read 2026-12-08). <!-- src: P -->

<!-- part -->
# REPORT B - 14 of 27
## Does it follow Anthropic's advice? (2 of 4)
**Answer:** Mostly. Of 14 design choices, 10 match Anthropic's published advice, 1 partly does, and 3 have no advice (last time: 8 matched, 2 went against it, 2 had none).

- **8.** Problems sent back for the builder to fix or answer: **matches**, with a warning against fixing every finding (Building effective agents; Claude Code best practices; read 2026-12-08). <!-- src: L A -->
- **9.** Restarting everyone from the round's best: **no advice** (none of the pages read; read 2026-12-08). <!-- src: A L M N O P Q R S -->
- **10.** Fresh AI sessions each phase: **matches** (Effective harnesses for long-running agents; Multi-agent research system; Claude Code best practices; read 2026-12-08). <!-- src: N M A -->
- **11.** A judge comparing versions two at a time: **matches** (A harness for every task; read 2026-12-07). <!-- src: D -->
- **12.** Limits on dollars and rounds: **matches** (Building effective agents; Claude Code best practices; read 2026-12-08). <!-- src: L A -->
- **13.** Merging only on your yes: **matches** (last time: went against it), "a person approving the merge" (Claude Code best practices; read 2026-12-08). <!-- src: A -->
- **14.** A report of short "Label: value" lines: **no advice** (Writing tools for agents; read 2026-12-08). <!-- src: P -->

<!-- part -->
# REPORT B - 15 of 27
## Does it follow Anthropic's advice? (3 of 4)
**Answer:** Mostly. Of 14 design choices, 10 match Anthropic's published advice, 1 partly does, and 3 have no advice (last time: 8 matched, 2 went against it, 2 had none).

On choice 11, Anthropic also found a single judging call "was the most consistent and aligned with human judgements" (Multi-agent research system; read 2026-12-08). <!-- src: M -->

Advice autopilot does not follow:

1. Match the effort to the task: one builder would do for a simple phase (Multi-agent research system; Building effective agents; read 2026-12-08). <!-- src: M L -->
2. Stop fix rounds at about 2: "most gains concentrate in the first two" (Repair rounds paper; Self-repair paper; read 2026-12-08). <!-- src: AI AH -->
3. Have the checker report only real errors: "A reviewer that's asked to find problems will always find something." (Claude Code best practices; read 2026-12-08). <!-- src: A -->
4. Keep some tests from the checker too: "We relied on held-out test sets to ensure we did not overfit." (Writing tools for agents; read 2026-12-08). <!-- src: P -->

<!-- part -->
# REPORT B - 16 of 27
## Does it follow Anthropic's advice? (4 of 4)
**Answer:** Mostly. Of 14 design choices, 10 match Anthropic's published advice, 1 partly does, and 3 have no advice (last time: 8 matched, 2 went against it, 2 had none).

- **5.** Keep a feature list in which the AI may change only the "passes" mark (Effective harnesses for long-running agents; read 2026-12-08). <!-- src: N -->
- **6.** Test the finished pages in a real browser (Effective harnesses for long-running agents; read 2026-12-08). <!-- src: N -->
- **7.** Pair a strong checker on another model with one on the same model (Cross-model review paper; read 2026-12-08). <!-- src: AG -->
- **8.** Check before each run that running in parallel is worth "about 15× more tokens than chats" (Multi-agent research system; read 2026-12-08). <!-- src: M -->

Done although the advice warns against it:

- Fixing or answering every finding (Claude Code best practices; read 2026-12-08). <!-- src: A -->
- Three builders on coding work (Multi-agent research system; read 2026-12-08). <!-- src: M -->
- Long runs with nobody watching; the limits and your yes on the merge soften this (Building a C compiler; read 2026-12-08). <!-- src: R -->

<!-- part -->
# REPORT B - 17 of 27
## How do other tools do it? (1 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

For each tool: how many tries it makes, what checks them, who picks, who merges. <!-- src: plans/research/autopilot-review-outside.md -->

1. **Cursor, best-of-n:** the same request on several AI models, each in its own copy. Nothing checks them ("compares runs only"); you pick, and it "does not merge changes back" (Cursor docs; read 2026-12-08). <!-- src: T -->
2. **Codex cloud:** one task per workspace; the page says nothing of several tries or of picking. You review, then make a commit or pull request "when you're ready" (Codex cloud docs; read 2026-12-08). <!-- src: U -->
3. **Jules:** you approve a plan before it changes code; the page says nothing of tries, picking or merging (Jules docs; read 2026-12-08). <!-- src: V -->

<!-- part -->
# REPORT B - 18 of 27
## How do other tools do it? (2 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

- **4.** **Devin:** many different tasks at once, not several tries at one. Checked by your test pipeline, browser tests and Devin Review; nothing picks; people merge (Devin docs; read 2026-12-08). <!-- src: W -->
- **5.** **OpenHands:** "several conversations in parallel", none repeated. The docs name no checker and no picking, and the page says nothing of merging (OpenHands docs; read 2026-12-08). <!-- src: X -->
- **6.** **Factory:** "an orchestrator that runs a team of agents in parallel", with automatic review and testing. Picking is not on the page; you "review the diff, and merge" (Factory docs; read 2026-12-08). <!-- src: Y -->
- **7.** **Amp:** nothing on parallel tries. Its "Oracle", a read-only reviewer on a different AI model, checks the work; nothing picks; merging is not on the page (Amp manual; read 2026-12-08). <!-- src: Z -->

<!-- part -->
# REPORT B - 19 of 27
## How do other tools do it? (3 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

- **8.** **Conductor:** several agents, each in its own workspace and branch, with a "Checks" page. You pick and you merge (Conductor docs; read 2026-12-08). <!-- src: AA -->
- **9.** **vibe-kanban:** workspaces on their own branches. People review the changes and send comments back; people pick and merge (vibe-kanban README; read 2026-12-08). <!-- src: AB -->
- **10.** **claude-squad:** several AI sessions in terminals, each in its own copy. Nothing checks them; you pick and commit (claude-squad README; read 2026-12-08). <!-- src: AC -->

The six systems from the last review, not opened again (read 2026-12-07):

- **11.** **Anthropic's planner, builder and evaluator setup:** 1 try. A separate evaluator uses the app in a browser; nothing picks; merging is not described (Harness design for long-running apps; read 2026-12-07). <!-- src: B -->

<!-- part -->
# REPORT B - 20 of 27
## How do other tools do it? (4 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

- **12.** **Bernstein, best-of-N:** up to 5 tries, each in its own copy. It advises a checker on another model; it picks by a score of tests, lint, a judge and run time; the caller merges (Bernstein docs; read 2026-12-07). <!-- src: I -->
- **13.** **Run5CodingAgentsInParallel:** 5 tries, each in its own copy. A hidden 20-case test suite kept outside the code ranks them; merging takes a flag or your word (no web address on record; read 2026-12-07). <!-- src: no label -->
- **14.** **Joche Ojeda's fan-out:** 3 tries, each in its own copy. Tests weed out first; then a person picks, or a judge compares two at a time by majority vote; a person approves the merge (Joche Ojeda's blog; read 2026-12-07). <!-- src: no label -->

<!-- part -->
# REPORT B - 21 of 27
## How do other tools do it? (5 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

- **15.** **Claude Code "Tournament":** several tries, each a different approach. Checking is a separate pattern; versions are compared two at a time until one wins; merging is not stated (A harness for every task; read 2026-12-07). <!-- src: D -->
- **16.** **Claude Code agent teams:** 3 to 5 sessions in one copy of the code, checked by hooks; nothing picks; merging is done by hand (Claude Code agent teams docs; read 2026-12-07). <!-- src: H -->

Autopilot's own choices against these:

- A different way of working per builder: as in the Tournament. Cursor varies the AI model instead; Bernstein sends identical tries (A harness for every task, read 2026-12-07; Cursor docs, read 2026-12-08; Bernstein docs, read 2026-12-07). <!-- src: D T I -->
- A checker on a different model: as in Amp's Oracle and Bernstein; Devin Review names no model (Amp manual, read 2026-12-08; Bernstein docs, read 2026-12-07; Devin docs, read 2026-12-08). <!-- src: Z I W -->

<!-- part -->
# REPORT B - 22 of 27
## How do other tools do it? (6 of 6)
**Answer:** None of the 10 tools checked today both tests the versions and picks one by itself; every one leaves the merge to a person (last time: none of 6 stopped at the first pass or merged by itself).

- Hidden tests: as in Run5CodingAgentsInParallel. CodeMonkeys, a research system, votes on AI-written tests; Cursor, claude-squad and Conductor have no tests (their pages; read 2026-12-07, read 2026-12-08). <!-- src: AE T AC AA -->
- Restarting from the best version: as in the research systems AIDE and SWE-Search; every product picks once (AIDE and SWE-Search papers; read 2026-12-08). <!-- src: AF AD T U W Y AA -->
- A judge comparing two at a time: as in the Tournament; Bernstein scores instead; Cursor, Codex and Conductor leave the pick to you (Tournament and Bernstein, read 2026-12-07; the others, read 2026-12-08). <!-- src: D I T U AA -->

What the research found:

- One same-model review plus one cross-model review caught 56.7% of planted errors, against 42.7% for two same-model reviews (Cross-model review paper; read 2026-12-08). <!-- src: AG -->
- Hidden tests bring cheating close to zero (Hidden-tests paper; read 2026-12-07). <!-- src: K -->
- Search that keeps improving the best version gained 23% (SWE-Search paper; read 2026-12-08), but can get stuck (AIDE paper; read 2026-12-08). <!-- src: AD AF -->

<!-- part -->
# REPORT B - 23 of 27
## Your earlier research notes
**Answer:** Of 8 things your repo's research notes advised, autopilot now does 3, partly does 3 and does not do 2 (last time: 7 not done, 1 done).

Done:

- A limit on rounds. <!-- src: autopilot.py:1627 -->
- A separate judge that sees the changes and the check results. <!-- src: autopilot.py:926-952 -->
- Waiting quietly before the start. <!-- src: state.json -->

Partly:

- A cost limit, but only per session, not for the whole run. <!-- src: autopilot.py:716 -->
- Checks the builders cannot edit, but only for files the director protects. <!-- src: autopilot.py:462-468 -->
- Keeping variety, but a restart still puts every builder on one version. <!-- src: autopilot.py:1650 -->

Not done:

- Nothing rates how strong a check is. <!-- src: autopilot.py:1407 -->
- A check that asks the real AI is tried up to 3 times and passes if 2 tries pass, so one bad answer in 3 goes unseen. <!-- src: autopilot.py:424 -->

Not read for this report:

- Codex's "--attempts" option: only search snippets, not its page. <!-- src: plans/research/autopilot-review-outside.md, Not read -->
- Amp's models page: the address returned "not found" (404). <!-- src: plans/research/autopilot-review-outside.md, Not read -->
- AlphaEvolve: not looked up. <!-- src: plans/research/autopilot-review-outside.md, Not read -->
- Run5CodingAgentsInParallel: no web address on record. <!-- src: plans/research/autopilot-review-outside.md, Not read -->

<!-- part -->
# REPORT B - 24 of 27
## The pages read (1 of 4)
**Answer:** 36 pages, each with the date it was read: 25 opened today, 8 Dec, and 11 from the last review on 7 Dec.

- Claude Code best practices: https://code.claude.com/docs/en/best-practices, read 2026-12-08
- Harness design for long-running apps: https://www.anthropic.com/engineering/harness-design-long-running-apps, read 2026-12-07
- Building multi-agent systems: https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them, read 2026-12-07
- A harness for every task: https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/, read 2026-12-07
- Claude Code subagents: https://code.claude.com/docs/en/sub-agents, read 2026-12-07
- Claude Code headless mode: https://code.claude.com/docs/en/headless, read 2026-12-07
- Claude Code changelog: https://code.claude.com/docs/en/changelog, read 2026-12-07
- Claude Code agent teams: https://code.claude.com/docs/en/agent-teams, read 2026-12-07
- Bernstein docs: https://docs.bernstein.run/en/latest/concepts/best-of-n/, read 2026-12-07

<!-- part -->
# REPORT B - 25 of 27
## The pages read (2 of 4)
**Answer:** 36 pages, each with the date it was read: 25 opened today, 8 Dec, and 11 from the last review on 7 Dec.

- Agent study (arXiv 2604.05868): https://arxiv.org/html/2604.05868v1, read 2026-12-07
- Hidden-tests paper: https://arxiv.org/html/2510.20270v1, read 2026-12-07
- Joche Ojeda's blog: https://jocheojeda.com/2026/06/18/fanning-out-coding-agents-across-git-worktrees/, read 2026-12-07
- Building effective agents (2024-12-19): https://www.anthropic.com/engineering/building-effective-agents, read 2026-12-08
- Multi-agent research system (2025-06-13): https://www.anthropic.com/engineering/multi-agent-research-system, read 2026-12-08
- Effective harnesses for long-running agents (2025-11-26): https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents, read 2026-12-08
- Effective context engineering (2025-09-29): https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents, read 2026-12-08
- Writing tools for agents (2025-09-11): https://www.anthropic.com/engineering/writing-tools-for-agents, read 2026-12-08

<!-- part -->
# REPORT B - 26 of 27
## The pages read (3 of 4)
**Answer:** 36 pages, each with the date it was read: 25 opened today, 8 Dec, and 11 from the last review on 7 Dec.

- Claude Code worktrees: https://code.claude.com/docs/en/worktrees, read 2026-12-08
- Building a C compiler (2026-02-05): https://www.anthropic.com/engineering/building-c-compiler, read 2026-12-08
- Anthropic engineering blog: https://www.anthropic.com/engineering, read 2026-12-08
- Cursor docs: https://docs.grok.com/build/agents-window/configuration/worktrees, read 2026-12-08
- Codex cloud docs: https://learn.chatgpt.com/docs/cloud, read 2026-12-08
- Jules docs: https://jules.google/docs/, read 2026-12-08
- Devin docs: https://docs.devin.ai/work-with-devin/devin-review, read 2026-12-08
- OpenHands docs: https://docs.openhands.dev/, read 2026-12-08
- Factory docs: https://docs.factory.com/, read 2026-12-08

<!-- part -->
# REPORT B - 27 of 27
## The pages read (4 of 4)
**Answer:** 36 pages, each with the date it was read: 25 opened today, 8 Dec, and 11 from the last review on 7 Dec.

- Amp manual: https://ampcode.com/manual, read 2026-12-08
- Conductor docs: https://www.conductor.build/docs/, read 2026-12-08
- vibe-kanban README: https://github.com/BloopAI/vibe-kanban, read 2026-12-08
- claude-squad README: https://github.com/smtg-ai/claude-squad, read 2026-12-08
- SWE-Search paper: https://arxiv.org/abs/2410.20285, read 2026-12-08
- CodeMonkeys paper: https://arxiv.org/abs/2501.14723, read 2026-12-08
- AIDE paper: https://arxiv.org/html/2502.13138v1, read 2026-12-08
- Cross-model review paper: https://arxiv.org/abs/2610.01471, read 2026-12-08
- Self-repair paper: https://arxiv.org/abs/2306.09896, read 2026-12-08
- Repair rounds paper: https://arxiv.org/abs/2604.10508, read 2026-12-08
