## Send-back

- Deciding comparison: the baseline set (64aee25) against the passing set (ad8895e) in confirmed majors, the study's score, and on seated + situp + getup for the sitting animation; "each step" is the five kept steps between them.
- Rule fired: n_below_two. Each side was judged once (one row each in results.tsv; README: "the passing set was judged once"). Score 15 vs 0, sitting 1 vs 0, kept steps 3, 1, 3, 3, 5, against a range of 11 (16, 5, 14) across round 10's three near-identical candidates. Kept 5 of 36 candidates, discarded 31.
- Collect: judge 64aee25 and ad8895e two more times each (three draws a side), same prompt 354f39e2fd638096 and filter 28432d29e0884b27.
- Collect: the run that wrote baseline.out and round-N/judge.out (scripts/capy_panel.py); the data names no flag for re-judging one commit.
- Collect: read seated, situp, getup per new row; a one-major sitting gap will not separate at three draws a side.
- Collect (optional, for "each step"): 1925c64, 52cc698, 1343c9a, cfc7eca two more draws each; shows the trend, settles no single step.
- Output dir: the round-4 essay that was in report/ moved to report/prev-2026-12-11/ (not read).
