<!-- REPORT B on autopilot run 1207-0a35: the last audit's six questions again; one phone screen per part; numbers from recompute.py -->

<!-- part -->
# REPORT B - 1 of 34
## Aims
- Answer: partly (was partly)
- Asked: "Review the autopilot run we just completed. I want you to investigate how well it went like last time."
- Run: 1207-0a35 (last run: 1207-aa23)
- Run folder: /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35
- Sources: files of the run folder, commits, autopilot.py lines
- Builder: b1, b2, b3
- Checker: k1, k2, k3, one per builder
- Check: c1 to c18
- Round: r1 to r6; phase 1 is r1, phase 2 r2 to r4, phase 3 r5 and r6
- Dollars: $54.32 (was $13.91)
- Mismatch: the run's report says was $15.05, recomputed $13.91
- Times the cost: 3.9, or 3.6 against the report's $15.05
- Why: 6 rounds of 3 builders and 3 checkers against 1 round, state.json
- Why: a round cost $6.54 to $12.89, logs/
- Why: phase 2 took r3 and r4 over a rubric shape two checker tests assumed, ASSUMED.md

<!-- part -->
# REPORT B - 2 of 34
## Aims (continued)
- Answer: partly (was partly)
- Why: r3's b3 changed the shape and broke 2 newer tests, findings/b3.r3.json
- Why: r4 redid the change from b1's seed, cc57060
- Why: phase 3 took r6; b1, b2 failed c1 in r5, results/b1.r5.c1.txt
- Why: k3 found finding 3 on b3 in r5, findings/b3.r5.md
- Tokens: 38.98 million (was 20.93 million)
- Mismatch: tokens reported 38,563,072, recomputed 38,978,066
- Mismatch: director and orchestrator tokens reported 845,462, recomputed 1,260,456
- Why mismatch: the director session, 395,187 tokens, sits in another project's folder and was not counted
- Mismatch: the run's report says was 20.90 million, recomputed 20.93 million
- Mismatch: last run's tokens reported 20,904,588, recomputed 20,929,876
- Mismatch: last run's director and orchestrator tokens reported 418,500, recomputed 443,788

<!-- part -->
# REPORT B - 3 of 34
## Aims (continued)
- Answer: partly (was partly)
- Asking: 1,006 s (was 815 s)
- Why: 7 menus against 5, director session log
- Waiting: 23 s (was 25 s)
- Working: 73,246 s (was 1,886 s)
- Idle: 19 h 11 min counted as working, logs/j.r4.a2.log
- Why idle: the judge hit the 5-hour limit at 9:13 PM ET; next attempt 4:23 PM ET the day after, logs/j.r4.a2.log
- Working less idle: 4,209 s
- Wall: 74,277 s (was 2,727 s)
- Start without me: happened, waiting 23 s, state.json
- Checks that don't depend on chance: partly, c13 c16 c17 call the model, criteria.json
- Today: c13 3 of 3, c16 3 of 3, c17 3 of 3, rerun.json
- Stop at first pass: removed, autopilot.py:1294
- Reseed from the best: happened 3 times (was not exercised), state.json

<!-- part -->
# REPORT B - 4 of 34
## The app
- Answer: yours, from the gallery
- Gallery folder: /home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/gallery
- Item: 1 of 4
- Input: /mcps-assignment grade 7 lab on cell membranes
- Output: lab, unit Cellular Structure and Processes, MS-LS1-2, 5 files, gallery/1.run.txt
- Pictures: 1-p1.png to 1-p3.png
- Item: 2 of 4
- Input: /mcps-assignment grade 6 worksheet on the water cycle
- Output: worksheet, unit Atmospheric Phenomenon, MS-ESS2-4, 5 files, gallery/2.run.txt
- Pictures: 2-p1.png to 2-p3.png

<!-- part -->
# REPORT B - 5 of 34
## The app (continued)
- Answer: yours, from the gallery
- Item: 3 of 4
- Input: /mcps-assignment grade 8 quiz on forces and motion
- Output: teacher page, unit Energy, Forces, and Motion, MS-PS2-2, 5 files, one rewrite round, gallery/3.run.txt
- Pictures: 3-p1.png to 3-p3.png
- Item: 4 of 4
- Input: /mcps-assignment grade 8 CER on why the Moon has phases
- Output: CER task, unit A Voyage through Space, MS-ESS1-1, 5 files, one rewrite round, gallery/4.run.txt
- Pictures: 4-p1.png, 4-p2.png
- Same 4 inputs last run: /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/gallery

<!-- part -->
# REPORT B - 6 of 34
## The app (continued)
- Answer: yours, from the gallery
- Checks: 18 of 18 on the kept build, results/b1.r6.json
- c1: Tests pass
- c2: Skill and critic agent files exist
- c3: MCPS policy rules stored with sources
- c4: Grade 6-8 science units with NGSS codes
- c5: Clean fixtures pass validator and flagger
- c6: Validator rejects an over-long field
- c7: Flagger catches AI-sounding wording
- c8: Renders HTML and Word files for all four types

<!-- part -->
# REPORT B - 7 of 34
## The app (continued)
- Answer: yours, from the gallery
- c9: Student sheet has no points or due date
- c10: Teacher page shows category, time, unit, standard
- c11: Driver writes all files on a clean pass
- c12: Errors with no files after 3 flagged rounds
- c13: Live run makes a valid grade 7 lab
- c14: Lab sheet layout is printable and complete
- c15: CER teacher page shows key and rubric table
- c16: Live worksheet has no AI prose
- c17: Live CER task has no AI prose
- c18: Public GitHub repo exists

<!-- part -->
# REPORT B - 8 of 34
## Pruning
- Answer: yes, nobody stopped, best build seeds each phase (was no, saved nothing)
- Stop rule: removed, autopilot.py:1294
- Sessions stopped early: 0 (was 2), jobs/
- Builder sessions: 18 started, 18 finished, jobs/
- Phase 2 seed: 6bab7f3, b1's phase 1 build, state.json
- Phase 3 seed: cc57060, b3's phase 2 build, state.json
- Set aside by the judge: b2 in r1, b1 and b2 in r4, b3 in r6, judge/
- Set aside unjudged: b3 in r1, b2 in r6, notes open, findings/b3.r1.json, findings/b2.r6.json
- Never checked: b1, b2 in r5, $3.71, results/b1.r5.json
- More: REPORT A, Phases

<!-- part -->
# REPORT B - 9 of 34
## Checkers
- Answer: yes, 3 findings (was not exercised)
- Found: 2 by checker tests, 1 by a checker's reading, findings/b1.r2.json, findings/b3.r5.json
- Sent back: all 3, state.json
- Marked fixed: 3 of 3, findings/b1.r4.json, findings/b1.r6.json
- Fixed by changing the data to fit the test: 2 of 3, cc57060
- Checker sessions: 16, $1.50 to $2.10 each, logs/
- Checkers' share: $29.11, 54% of $54.32, logs/
- No session: k1, k2 in r5, their builds failed c1, results/b1.r5.json
- Checker tests: 54 written, 45 ran, checker-tests/
- Checker model: fable, agents/checker.md:4
- Today: 3 of 3 finding tests pass, rerun.json
- More: REPORT A, Findings
- More: REPORT A, Checker tests

<!-- part -->
# REPORT B - 10 of 34
## Inefficiencies
- Answer: yes, 5 in the run, 6 in the design (was yes, 5)
- Waste 1: 19 h 11 min idle after the judge's limit; no retry after the 10:50 PM ET reset, logs/j.r4.a2.log
- Waste 2: r3, $9.97, no fix of a finding kept; the tie went to b1 by number, findings/b3.r3.json
- Waste 3: checkers are 54% of the cost, $29.11, logs/
- Waste 4: r5 builders b1, b2, $3.71, never checked, results/b1.r5.json
- Waste 5: 9 checker tests written in r6 never ran, checker-tests/p3
- Design 1: a build's checks run in self-check, in the clean checkout and on main, autopilot.py:1722, autopilot.py:826, autopilot.py:978

<!-- part -->
# REPORT B - 11 of 34
## Inefficiencies (continued)
- Answer: yes, 5 in the run, 6 in the design (was yes, 5)
- Design 1 also: model checks run up to 3 times, autopilot.py:424
- Design 2: phase n reruns the checks of phases 1 to n on every build, autopilot.py:821
- Design 3: each phase runs n full builder sessions and keeps one, autopilot.py:1685
- Design 4: a reseed round has n builders fix the same findings from one commit, autopilot.py:1650-1658
- Design 5: a checker session runs on every passing build, kept or not, autopilot.py:844-861
- Design 6: the gallery reruns the outputs in its own checkout, autopilot.py:1032

<!-- part -->
# REPORT B - 12 of 34
## Inefficiencies (continued)
- Answer: yes, 5 in the run, 6 in the design (was yes, 5)
- Left out of the $54.32: director session, 395,187 tokens
- Left out of the $54.32: orchestrator session, 865,269 tokens
- Left out of the $54.32: evaluator session, 459,867 tokens
- Left out of the $54.32: model calls of c13, c16, c17 on each checked build, criteria.json
- Left out of the $54.32: the 4 gallery runs, gallery/1.run.txt
- Left out of the $54.32: the 2 failed judge attempts, logs/j.r4.a2.log

<!-- part -->
# REPORT B - 13 of 34
## Design
- Answer: partly (was partly)
- Step 1 Judge rarely runs: repaired, autopilot.py:1294, autopilot.py:1580
- Step 2 Builders do not differ: partly; approach lines differ, one seed a round, autopilot.py:772, autopilot.py:1650
- Step 3 Stop fires late: repaired, the stop is removed, autopilot.py:1294
- Step 4 Checker re-runs the builder's criteria: partly; checker tests added, autopilot.py:827, autopilot.py:844-861
- Step 5 No end: repaired, a round cap, autopilot.py:1627
- Step 6 Reseed loses diversity: still so, autopilot.py:1650
- Step 6 in this run: r6 builds differ by 55, 42, 52 added lines, f39161f e5bc984 261d31b

<!-- part -->
# REPORT B - 14 of 34
## Design (continued)
- Answer: partly (was partly)
- Can pass 1: the merge gate checks only that a report exists, autopilot.py:1596
- Can pass 2: nothing makes a checker write tests; last-phase tests never run, autopilot.py:485, autopilot.py:827
- Can pass 3: protected files are unhashed and only what the director puts there, autopilot.py:316-323
- Can pass 4: caps always show as fired; every session writes a cap file, autopilot.py:718, autopilot.py:2048
- Can pass 5: the judge restarts without limit, autopilot.py:946-948
- Can pass 6: a round with every build dropped still uses a round, autopilot.py:1653
- Can pass 7: a builder in a long check can be killed as stalled, autopilot.py:583, autopilot.py:54

<!-- part -->
# REPORT B - 15 of 34
## Design (continued)
- Answer: partly (was partly)
- Difference a: checker.md:66 says no builder sees the tests; the next prompt carries a failing test's output, autopilot.py:837-838
- Difference b: checker.md:66 says tests run on every later build; last-phase tests never run, autopilot.py:485
- Difference c: builder.md:12-13 says a checker runs the checks; the script runs them, autopilot.py:826
- Difference d: director.md:55-57 says every clean checkout gets protected files; the gallery's does not, autopilot.py:1032
- Difference e: orchestrator.md:29 calls 15 silent minutes a stall; one check may run 30 min, autopilot.py:583, autopilot.py:54
- Difference f: orchestrator.md:46 drops after two restarts; the script only counts them, autopilot.py:625
- Difference g: evaluator.md:167-168 makes the merge the user's; the script checks only the report, autopilot.py:1596
- Tests with a real model: none, test/machine/
- Fault patches: 7 (was none), test/faults/autopilot/
- Tests: 5 quick, 50 machine, test/quick/autopilot.bats

<!-- part -->
# REPORT B - 16 of 34
## Anthropic guidance
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Choice 1 Director with phases: agrees, N A, read 2026-12-08
- Choice 2 Three parallel builders: partly agrees, L M, read 2026-12-08
- Choice 3 Different approach lines: agrees (was differs), D, read 2026-12-07
- Choice 4 Worktrees: agrees, Q, read 2026-12-08
- Choice 5 Checks on a clean checkout: agrees, A R, read 2026-12-08
- Choice 6 Checker on a different model: no guidance, A, read 2026-12-08
- Choice 7 Checker tests kept from the builder: agrees, P, read 2026-12-08
- Choice 8 Findings sent back and answered: agrees, with a warning, L A, read 2026-12-08
- Choice 9 Reseed from the round's best: no guidance, A L M N O P Q R S, read 2026-12-08
- Choice 10 Fresh sessions each phase: agrees, N M A, read 2026-12-08

<!-- part -->
# REPORT B - 17 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Choice 11 Pairwise judge: agrees, D, read 2026-12-07
- Choice 12 Dollar and round caps: agrees, L A, read 2026-12-08
- Choice 13 Merge on the user's yes: agrees (was differs), A, read 2026-12-08
- Choice 14 Label and value report: no guidance, P, read 2026-12-08
- On 2: "Most coding tasks involve fewer truly parallelizable tasks than research.", M, read 2026-12-08
- On 8: "If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen.", A, read 2026-12-08
- On 11: a single judge call "was the most consistent and aligned with human judgements", M, read 2026-12-08
- On 13: "a person approving the merge", A, read 2026-12-08

<!-- part -->
# REPORT B - 18 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Not followed 1: effort scaled to the task, one builder for a simple phase, M L, read 2026-12-08
- Not followed 2: fix rounds capped near 2, "most gains concentrate in the first two", AI AH, read 2026-12-08
- Not followed 3: a checker that reports correctness gaps only, "A reviewer that's asked to find problems will always find something.", A, read 2026-12-08
- Not followed 4: tests held back from the checker itself, "We relied on held-out test sets to ensure we did not overfit.", P, read 2026-12-08
- Not followed 5: a feature list in which only a `passes` field may change, N, read 2026-12-08

<!-- part -->
# REPORT B - 19 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Not followed 6: end-to-end testing in a browser where there is a UI, N, read 2026-12-08
- Not followed 7: a strong cross-model checker paired with a same-model review, AG, read 2026-12-08
- Not followed 8: a check before each run that the parallel cost pays, "about 15× more tokens than chats", M, read 2026-12-08
- Warned against, done: fixing and answering every finding, A, read 2026-12-08
- Warned against, done: 3 builders on coding work, M, read 2026-12-08
- Warned against, done: long unattended runs; caps and the user's yes soften it, R, read 2026-12-08

<!-- part -->
# REPORT B - 20 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Links: A to AI
- A: https://code.claude.com/docs/en/best-practices, read 2026-12-08
- B: https://www.anthropic.com/engineering/harness-design-long-running-apps, read 2026-12-07
- C: https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them, read 2026-12-07
- D: https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/, read 2026-12-07
- E: https://code.claude.com/docs/en/sub-agents, read 2026-12-07
- F: https://code.claude.com/docs/en/headless, read 2026-12-07
- G: https://code.claude.com/docs/en/changelog, read 2026-12-07
- H: https://code.claude.com/docs/en/agent-teams, read 2026-12-07

<!-- part -->
# REPORT B - 21 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- I: https://docs.bernstein.run/en/latest/concepts/best-of-n/, read 2026-12-07
- J: https://arxiv.org/html/2604.05868v1, read 2026-12-07
- K: https://arxiv.org/html/2510.20270v1, read 2026-12-07
- L: https://www.anthropic.com/engineering/building-effective-agents, dated 2024-12-19, read 2026-12-08
- M: https://www.anthropic.com/engineering/multi-agent-research-system, dated 2025-06-13, read 2026-12-08
- N: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents, dated 2025-11-26, read 2026-12-08
- O: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents, dated 2025-09-29, read 2026-12-08

<!-- part -->
# REPORT B - 22 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- P: https://www.anthropic.com/engineering/writing-tools-for-agents, dated 2025-09-11, read 2026-12-08
- Q: https://code.claude.com/docs/en/worktrees, read 2026-12-08
- R: https://www.anthropic.com/engineering/building-c-compiler, dated 2026-02-05, read 2026-12-08
- S: https://www.anthropic.com/engineering, read 2026-12-08
- T: https://docs.grok.com/build/agents-window/configuration/worktrees, read 2026-12-08
- U: https://learn.chatgpt.com/docs/cloud, read 2026-12-08
- V: https://jules.google/docs/, read 2026-12-08
- W: https://docs.devin.ai/work-with-devin/devin-review, read 2026-12-08
- X: https://docs.openhands.dev/, read 2026-12-08

<!-- part -->
# REPORT B - 23 of 34
## Anthropic guidance (continued)
- Answer: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance)
- Y: https://docs.factory.com/, read 2026-12-08
- Z: https://ampcode.com/manual, read 2026-12-08
- AA: https://www.conductor.build/docs/, read 2026-12-08
- AB: https://github.com/BloopAI/vibe-kanban, read 2026-12-08
- AC: https://github.com/smtg-ai/claude-squad, read 2026-12-08
- AD: https://arxiv.org/abs/2410.20285, read 2026-12-08
- AE: https://arxiv.org/abs/2501.14723, read 2026-12-08
- AF: https://arxiv.org/html/2502.13138v1, read 2026-12-08
- AG: https://arxiv.org/abs/2610.01471, read 2026-12-08
- AH: https://arxiv.org/abs/2306.09896, read 2026-12-08
- AI: https://arxiv.org/abs/2604.10508, read 2026-12-08

<!-- part -->
# REPORT B - 24 of 34
## Other systems
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 1: Cursor best-of-n, T, read 2026-12-08
- Attempts: the same prompt on N models, a worktree each, T, read 2026-12-08
- Verifier: none, "compares runs only", T, read 2026-12-08
- Pick: the user, T, read 2026-12-08
- Merge: "does not merge changes back", T, read 2026-12-08
- System 2: Codex cloud, U, read 2026-12-08
- Attempts: one task per workspace; several attempts not on the page, U, read 2026-12-08
- Verifier: the user reviews, U, read 2026-12-08
- Pick: not on the page, U, read 2026-12-08
- Merge: a commit or PR "when you're ready", U, read 2026-12-08

<!-- part -->
# REPORT B - 25 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 3: Jules, V, read 2026-12-08
- Attempts: not on the page, V, read 2026-12-08
- Verifier: the user approves a plan first, V, read 2026-12-08
- Pick: not on the page, V, read 2026-12-08
- Merge: not on the page, V, read 2026-12-08
- System 4: Devin, W, read 2026-12-08
- Attempts: many tasks in parallel, not several at one task, W, read 2026-12-08
- Verifier: CI, browser testing, Devin Review, W, read 2026-12-08
- Pick: none, W, read 2026-12-08
- Merge: people, W, read 2026-12-08

<!-- part -->
# REPORT B - 26 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 5: OpenHands, X, read 2026-12-08
- Attempts: "several conversations in parallel", none repeated, X, read 2026-12-08
- Verifier: none in the docs, X, read 2026-12-08
- Pick: none in the docs, X, read 2026-12-08
- Merge: not on the page, X, read 2026-12-08
- System 6: Factory, Y, read 2026-12-08
- Attempts: "an orchestrator that runs a team of agents in parallel", Y, read 2026-12-08
- Verifier: automations for review and QA, Y, read 2026-12-08
- Pick: not on the page, Y, read 2026-12-08
- Merge: the user, "review the diff, and merge", Y, read 2026-12-08

<!-- part -->
# REPORT B - 27 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 7: Amp, Z, read 2026-12-08
- Attempts: nothing on parallel attempts, Z, read 2026-12-08
- Verifier: the Oracle, read-only, on a different model, Z, read 2026-12-08
- Pick: none, Z, read 2026-12-08
- Merge: not on the page, Z, read 2026-12-08
- System 8: Conductor, AA, read 2026-12-08
- Attempts: parallel agents, a workspace and branch each, AA, read 2026-12-08
- Verifier: a "Checks" page, AA, read 2026-12-08
- Pick: the user, AA, read 2026-12-08
- Merge: the user, AA, read 2026-12-08

<!-- part -->
# REPORT B - 28 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 9: vibe-kanban, AB, read 2026-12-08
- Attempts: workspaces on their own branches, AB, read 2026-12-08
- Verifier: humans review diffs, comments go back, AB, read 2026-12-08
- Pick: humans, AB, read 2026-12-08
- Merge: humans, AB, read 2026-12-08
- System 10: claude-squad, AC, read 2026-12-08
- Attempts: several terminal agents, a worktree each, AC, read 2026-12-08
- Verifier: none, AC, read 2026-12-08
- Pick: the user, AC, read 2026-12-08
- Merge: the user commits, AC, read 2026-12-08

<!-- part -->
# REPORT B - 29 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 11: Anthropic planner, generator, evaluator, B, read 2026-12-07
- Attempts: 1, B, read 2026-12-07
- Verifier: separate evaluator drives the app with Playwright, B, read 2026-12-07
- Pick: none, B, read 2026-12-07
- Merge: not described, B, read 2026-12-07
- System 12: Bernstein best-of-N, I, read 2026-12-07
- Attempts: up to 5, worktrees, I, read 2026-12-07
- Verifier: cross-model verifier advised, I, read 2026-12-07
- Pick: score of tests, lint, judge, runtime, I, read 2026-12-07
- Merge: the caller, I, read 2026-12-07

<!-- part -->
# REPORT B - 30 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 13: Run5CodingAgentsInParallel, no label, read 2026-12-07
- Attempts: 5, worktrees, no label, read 2026-12-07
- Verifier: hidden 20-case suite outside the repo, no label, read 2026-12-07
- Pick: rank by hidden tests, no label, read 2026-12-07
- Merge: a flag or the user's word, no label, read 2026-12-07
- System 14: Joche Ojeda fan-out, no label, read 2026-12-07
- Attempts: 3, worktrees, no label, read 2026-12-07
- Verifier: tests eliminate first, no label, read 2026-12-07
- Pick: human, or pairwise judge by majority vote, no label, read 2026-12-07
- Merge: a human approves, no label, read 2026-12-07

<!-- part -->
# REPORT B - 31 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- System 15: Claude Code Tournament, D, read 2026-12-07
- Attempts: N, by approach, D, read 2026-12-07
- Verifier: adversarial verification, a separate pattern, D, read 2026-12-07
- Pick: pairwise until one wins, D, read 2026-12-07
- Merge: not stated, D, read 2026-12-07
- System 16: Claude Code agent teams, H, read 2026-12-07
- Attempts: 3 to 5, no worktrees, H, read 2026-12-07
- Verifier: hooks, H, read 2026-12-07
- Pick: none, H, read 2026-12-07
- Merge: interactive only, H, read 2026-12-07

<!-- part -->
# REPORT B - 32 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- Choice 3 Same as: Tournament, D, read 2026-12-07
- Choice 3 Unlike: Cursor varies the model, T, read 2026-12-08
- Choice 3 Unlike: Bernstein sends identical attempts, I, read 2026-12-07
- Choice 6 Same as: Amp's Oracle, Z, read 2026-12-08
- Choice 6 Same as: Bernstein, I, read 2026-12-07
- Choice 6 Unlike: Devin Review names no model, W, read 2026-12-08
- Choice 7 Same as: Run5's hidden suite, no label, read 2026-12-07
- Choice 7 Unlike: CodeMonkeys votes on model-written tests, AE, read 2026-12-08
- Choice 7 Unlike: Cursor, claude-squad, Conductor have no tests, T AC AA, read 2026-12-08
- Choice 9 Same as: AIDE and SWE-Search, AF AD, read 2026-12-08
- Choice 9 Unlike: every product ranks once and stops, T U W Y AA, read 2026-12-08

<!-- part -->
# REPORT B - 33 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- Choice 11 Same as: Tournament, D, read 2026-12-07
- Choice 11 Unlike: Bernstein scores, I, read 2026-12-07
- Choice 11 Unlike: Cursor, Codex, Conductor leave the pick to a person, T U AA, read 2026-12-08
- Evidence: AIDE improves "the best non-buggy solution" and can get stuck, AF, read 2026-12-08
- Evidence: SWE-Search, tree search with a value agent, 23% relative gain, AD, read 2026-12-08
- Evidence: a same-model plus a cross-model review caught 56.7% of planted errors against 42.7%, AG, read 2026-12-08
- Evidence: repair rounds, "most gains concentrate in the first two", AI, read 2026-12-08
- Evidence: hidden tests bring cheating near 0, K, read 2026-12-07

<!-- part -->
# REPORT B - 34 of 34
## Other systems (continued)
- Answer: none of the 10 opened today checks and picks alone (was none of 6 stops at first pass or merges alone)
- Our research: 3 followed, 3 partly, 2 not (was 7 not followed, 1 addressed)
- Followed: a round cap, autopilot.py:1627
- Followed: a separate judge sees diffs and check output, autopilot.py:926-952
- Followed: the idle wait before the start, state.json
- Partly: a cost cap per session only, autopilot.py:716
- Partly: checks the builder cannot edit, autopilot.py:462-468
- Partly: reseed still puts every branch on one commit, autopilot.py:1650
- Not followed: nothing rates check strength, autopilot.py:1407
- Not followed: model checks pass on 2 of 3 runs, autopilot.py:424
- Not read: Codex `--attempts`, search snippets only
- Not read: Amp models page, the address returned 404
- Not read: AlphaEvolve, not looked up
- Not read: Run5, no address on record
