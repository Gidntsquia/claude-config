# Research: why the capybara worker/judge loop stalls, and published fixes

Gathered 2026-12-11, about 09:40-09:55 ET, by six researcher runs. "opened" = the page was read; "abstract" = only the abstract page; "summary" = search summary only (treat as unverified).

## Why the loop stalls (repo evidence)
- Majors per round, three judges summed: r1 216, r2 207, r3 213, r4 188, r5 197, r6 207, r7 188, r8 180, r9 183, r10 199, r11 179, r12 194, r13 202, r14 189, r15 182, r16 177, r17 169, r18 181, r19 177, r20 175. Round 21 has no log line. Swings of 10-25 between rounds; rejected sets scored 205 and 240 at calibration 2.
- `scripts/capy_panel_prompt.txt`: line 16 "The owner of the program rejected this drawing as unlike the real animal."; lines 25 and 51 "three at least"; line 32 "When you are unsure ... rate it major". The parser needs 3 or more FAULT lines (`scripts/capy_panel.py:23`). In 60 judge-rounds no animation got fewer than 3 majors from any judge.
- PASS: `scripts/capy_panel.py:425-426` (per judge), `:447` (round). Nothing compares a round with an earlier one, keeps a best round or reverts.
- No set was ever judged that should PASS; calibration only checks that rejected sets FAIL (`capy_panel.py:31-32, 589`).
- Reversed parameters: HEAD_DROP 4.5, 3, 1, 3, 4, -5, 2; NECK_SCRUFF 3, 4, 0, 8, 3; HEAD_WALK_A 0.04, 0.16, 0.03, 0.09, 0.17, 0.14, 0.2; muzzle front rounded, squared, rounded, upright; LIE_SINK 4.5, 6.5, 2.5, 1.5, 2, 13, 5.
- Reversed demands: head "a level box with a flat top" (r18) then "a small rounded wedge ... sloping forehead" (r19); head top "runs straight into the back line" (r16), "held high and upright" (r17), "carried level and high" (r20).
- Round 20 agreement on (animation, part) majors: 32 by all three judges, 16 by two, 19 by one.
- Cost: about $2.60-2.80 per round (about $0.90 per judge), 20 rounds about $54; rounds 30-45 minutes apart.

## The seated animations (repo evidence)
- `seated` 1 frame; `situp` and `getup` 5 frames each (`capy_parts.py:2039 seated()`, `:2253 changes()`, `:2152 blend`, `:2210 planted`; `SIT_STEPS` 0.26, 0.55, 0.84; lie-to-sit uses quarter steps).
- Judges are shown no sitting photo: seated, getup and situp get only the standing and lying sheets (`capy_panel.py:73-80, 179-209`). `plans/r8/ref/sitting_sideways.jpg` is used only by `seatfit3.py`.
- Rounds 19-21, named by all three judges: "the body shrinks as it sits up", "squat triangle/pear ... like a sitting frog", "no neck", "no hind foot". Each was filed under one part and answered with part sizes.
- The seated barrel is `SEAT_LEN_K` 0.562 of the standing length and `SEAT_DEPTH_K` 1.493 of its depth; in-betweens blend these linearly, so the body shortens by about 35% in situp frames 2-4.
- `measure` checks part sizes only on walk and roll; `pose_changes_have_no_pop` (`src/capybara.rs:2443`) does not cover lie-to-sit.
- Sitting references on Commons, not downloaded: "Capybara Sitting Sideways (18114724916).jpg", "Capybara young and adult Sydney Zoo 2023-01-02.jpg", "Wasserschwein-Capybara.JPG"; videos unchecked: "Capybara Ueno Zoo 2009.ogv", "Capybaras at Kaliningrad Zoo.webm".

## Published systems: keeping only what improves
- Karpathy autoresearch (opened, https://raw.githubusercontent.com/karpathy/autoresearch/master/program.md): one metric per experiment; a change that does not beat the best is reset; `results.tsv` holds commit, metric, status keep/discard/crash, description.
- OPRO (opened, https://arxiv.org/html/2309.03409): the optimiser is shown the best 20 past solutions with scores, best last; several candidates per step; without this, near-identical candidates scored 49.4 vs 71.8 and the search was unstable.
- Idea2Img (opened, https://arxiv.org/html/2310.08541v2): GPT-4V sees all drafts of a round, picks the best, and a memory of every past round's feedback is read at each revision; users preferred the iterated result 56.7% vs 29.8% for round one.
- MT-Bench (opened, https://arxiv.org/html/2306.05685v4): pairwise judging in both orders, a win only when both agree, else a tie; same verdict after swapping: GPT-4 65%, Claude-v1 23.8%.
- GenArena (abstract, https://arxiv.org/abs/2602.06013): VLM pairwise judging matched a human leaderboard at Spearman 0.86 vs 0.36 pointwise.
- Tripathi et al. (abstract, https://arxiv.org/abs/2504.14716): pairwise preferences flipped on distractor features in about 35% of cases vs 9% for absolute scores.
- Rating Roulette (opened, https://arxiv.org/html/2510.27106): the most consistent judge gave the same verdict in all three identical runs 61.3% of the time; majority of 3 runs raised accuracy 69.8 to 72.3; 5 or 10 runs added nothing.

## Published systems: judges that go soft
- Stability vs. Manipulability (opened, https://arxiv.org/html/2606.05384v1): a neutral re-ask changed 0 of 200 verdicts; arguing against the verdict reversed 49%, an authority framing 74%.
- Xu et al. (abstract, https://arxiv.org/abs/2402.11436): self-bias grows when one model writes, critiques and revises its own output; it shrinks with outside feedback.
- Eugene Yan's survey (opened, https://eugeneyan.com/writing/llm-evaluators/): unanchored absolute grading is itself generous (GPT-4 4.7 where humans gave 2.9); EvalGen false-failure rates 0.10 and 0.39.
- No study was found of fresh, memoryless judges growing generous from seeing two unlabelled versions, and none of a judge told that a picture is a revision.

## Published systems: strict judges without forced findings
- Hamel Husain, critique shadowing (opened, https://hamel.dev/blog/posts/llm-judge/): binary pass/fail with a written critique; the owner's own labelled examples go into the prompt; the judge is frozen and measured against held-out owner labels, true-positive and true-negative rates separately; Honeycomb's judge passed 90% agreement in 3 iterations; re-measure after any change.
- Anthropic, agent evals (opened, https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): deterministic graders where possible; give the grader an explicit way out; one isolated judge per dimension; calibrate against human graders.
- cubic (opened, https://www.zenml.io/llmops-database/reducing-false-positives-in-ai-code-review-agents-through-architecture-refinement): reasoning required before each finding plus a confidence field, specialised agents; false positives down 51%, recall unchanged.
- Uber uReview (opened, https://www.uber.com/us/en/blog/ureview/): a second-pass grader scores each finding's confidence and prunes by threshold; 75% of comments marked useful.
- CriticGPT (opened, https://arxiv.org/html/2407.00215): rewarding more findings trades real catches against nitpicks and hallucinated faults along one curve; shipped at about 4 findings.
- TICK (abstract, https://arxiv.org/abs/2410.03608): fixed yes/no checklist; agreement with humans 46.4% to 52.2%. EvalGen (abstract, https://arxiv.org/abs/2404.12272) names "criteria drift".
- Hamel, evals (opened, https://hamel.dev/blog/posts/evals/): cheap assertions run on every change before any model-based judge.

## The unanimous rule and noise
- With 3 judges and 10 animations, a truly good drawing passes half the time only if each verdict raises a false major under 2.3% of the time ((1-p)^30 = 0.5); at 10% it passes 4% of the time.
- Not sourced (no published implementation found): re-asking a lone dissenting judge; requiring a fault to point at a visible difference from the photo; a worst-to-best ranking of animations; a reference photo per pose; one change per round; judging a real photo reduced to cell size.
