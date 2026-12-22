<!-- proj: each screen is a picture; its title, Answer and sentences are the comment over it, then a comment with the files behind it and the builders' ids (docs/report-style.md) -->

<!-- part -->
<!-- 1 of 8: The app
**Answer:** The app is built and waits for your yes to go on main; all 2 checks pass.
- You asked for this: "Make answer.txt hold 42, and say who made it".
- The command that starts it is "cat answer.txt".
-->
<!-- src: DIRECTIVE.md; results/b2.r3.json; state.json -->
![screen 1](report/01.png)

<!-- part -->
<!-- 2 of 8: The answer
**Answer:** Given "What is the answer?", the app produced this.
- The output goes on below this screen; gallery item 1 has all of it.
-->
<!-- src: gallery item 1, gallery/index.html -->
![screen 2](report/02.png)

<!-- part -->
<!-- 3 of 8: Directions tried, phase 1
**Answer:** The Plain builder's version was kept in phase 1.
- The Plain builder had this direction: Build phase 1 the Plain way: one script only.
- The Tabled builder had this direction: Build phase 1 the Tabled way: from a data table.
- The version was kept in round 2 of the phase.
- The judge kept the Plain builder's version and said: "the smallest change that passes every check."
- Only the Plain builder's checker raised "Check edited to pass" and 1 problem without a title.
- Only the Tabled builder's checker raised "Paper not tried".
-->
<!-- src: directions/p1/b1.md to b2.md; judge/r2/JUDGE.md; findings/b<k>.r1.json; results/b<k>.r1.files.txt; names: the Plain builder is b1, the Tabled builder is b2 -->
![screen 3](report/03.png)

<!-- part -->
<!-- 4 of 8: Directions tried, phase 2
**Answer:** The Tabled builder's version was kept in phase 2.
- The Plain builder had this direction: Build phase 2 the Plain way: one script only.
- The Tabled builder had this direction: Build phase 2 the Tabled way: from a data table.
- It was the only version with no failed check and no open problem, so no judge compared it.
- Only the Plain builder's checker raised "Paper not tried".
- The Tabled builder's version had nothing only it had.
-->
<!-- src: directions/p2/b1.md to b2.md; judge/r3/JUDGE.md; findings/b<k>.r3.json; results/b<k>.r3.files.txt; names: the Plain builder is b1, the Tabled builder is b2 -->
![screen 4](report/04.png)

<!-- part -->
<!-- 5 of 8: What was checked
**Answer:** All 2 checks passed.
- "The answer file holds 42" passed.
- "The who file names its maker" passed.
-->
<!-- src: results/b2.r3.json; criteria.json -->
![screen 5](report/05.png)

<!-- part -->
<!-- 6 of 8: Open notes
**Answer:** No problems are open.
-->
<!-- src: findings/b2.r3.json; NOTDONE.md; names: the Plain builder is b1, the Tabled builder is b2 -->
![screen 6](report/06.png)

<!-- part -->
<!-- 7 of 8: The run
**Answer:** The run took 1 min and cost $4.25 over 2 phases and 3 rounds.
- It used 1,700 tokens.
- Asking you took 1 min.
- Waiting for the first builder took 1 min.
- The work took 1 min.
- It began at CLOCK and ended at CLOCK.
- The run started 6 builder sessions and kept 1 version.
- Phase 1 took 2 rounds, and the Plain builder's version came out best.
- In phase 1 the other versions were set aside: the Tabled builder's (1 of 1 checks).
- Round 2 of phase 1 went on from the Tabled builder's version.
- Phase 2 took 1 round, and the Tabled builder's version came out best.
-->
<!-- src: logs/; state.json; names: the Plain builder is b1, the Tabled builder is b2 -->
![screen 7](report/07.png)

<!-- part -->
<!-- 8 of 8: The run (2)
**Answer:** The run took 1 min and cost $4.25 over 2 phases and 3 rounds.
- In phase 2 the other versions were set aside: the Plain builder's (2 of 2 checks).
- On the versions kept, the checkers found 1 problem: 1 fixed, 0 left with the builder's reason, 0 still open.
- The judge compared versions 1 time.
- The merge waits for your yes.
- This run exercised every part of the system.
- The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls.
-->
<!-- src: logs/; state.json; names: the Plain builder is b1, the Tabled builder is b2 -->
![screen 8](report/08.png)
