<!-- proj: each screen is a picture; its title, Answer and sentences are the comment over it, then a comment with the files behind it and the builders' ids (docs/report-style.md) -->

<!-- part -->
<!-- 1 of 6: The app
**Answer:** No version was kept: the run stopped at its round limit in phase 1.
- You asked for this: "Make answer.txt hold 42, and say who made it".
- The command that starts the version that came closest is "cat answer.txt".
- On the version that came closest, 1 of 2 checks pass.
-->
<!-- src: DIRECTIVE.md; results/b1.r1.json; state.json -->
![screen 1](report/01.png)

<!-- part -->
<!-- 2 of 6: Directions tried
**Answer:** No version was kept in phase 1, because the run stopped at its round limit.
- The Plain builder had this direction: Build phase 1 the Plain way: one script only.
- Only the Plain builder's first version changed answer.txt, rounds.txt and who.txt.
-->
<!-- src: directions/p1/b1.md to b1.md; findings/b<k>.r1.json; results/b<k>.r1.files.txt; names: the Plain builder is b1 -->
![screen 2](report/02.png)

<!-- part -->
<!-- 3 of 6: What was checked
**Answer:** 1 of 2 checks failed: The answer file holds 42.
- "The answer file holds 42" failed.
- "The who file names its maker" passed.
-->
<!-- src: results/b1.r1.json; criteria.json -->
![screen 3](report/03.png)

<!-- part -->
<!-- 4 of 6: Open notes
**Answer:** No problems are open.
-->
<!-- src: findings/b1.r1.json; NOTDONE.md; names: the Plain builder is b1 -->
![screen 4](report/04.png)

<!-- part -->
<!-- 5 of 6: The run
**Answer:** The run stopped at its round limit in phase 1 and kept no version.
- It cost $0.50.
- It used 200 tokens.
- Asking you took 1 min.
- Waiting for the first builder took 1 min.
- The work took 1 min.
- The whole run took 1 min.
- It began at CLOCK and ended at CLOCK.
- The run started 1 builder session and kept 0 versions.
- Phase 1 took 1 round, and the Plain builder's version came out best.
- On the versions kept, the checkers found 0 problems: 0 fixed, 0 left with the builder's reason, 0 still open.
-->
<!-- src: logs/; state.json; names: the Plain builder is b1 -->
![screen 5](report/05.png)

<!-- part -->
<!-- 6 of 6: The run (2)
**Answer:** The run stopped at its round limit in phase 1 and kept no version.
- No judge ran, because no round had two versions to compare.
- Nothing was merged.
- This run did not exercise these parts of the system: phase seed, findings send-back, checker tests, reseed, judge, merge wait.
- The cost leaves out the director, orchestrator and evaluator sessions and the live checks' model calls.
-->
<!-- src: logs/; state.json; names: the Plain builder is b1 -->
![screen 6](report/06.png)
