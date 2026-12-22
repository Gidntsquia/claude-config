# Research: keeping autopilot's builders different (2026-12-08)

From the researcher's replies. Outside part read 9:54–9:55 PM ET on 2026-12-08.

## Systems already read: independent or restart

- Independent until one pick at the end: Cursor best-of-n (label T), Bernstein best-of-N (I), Run5CodingAgentsInParallel, Joche Ojeda's fan-out, Claude Code Tournament (D), Conductor (AA), claude-squad (AC).
- Restart from one winner: only the research systems AIDE (AF) and SWE-Search (AD), which keep improving the best version. No product restarts its attempts.
- Read dates: T, AA, AC, AD, AF on 2026-12-08; I and D on 2026-12-07.
- Source: `plans/audit/1207-0a35/B.md` lines 259-314; `plans/research/autopilot-review-outside.md`.

## Anthropic guidance

- The only statement found is the Tournament pattern: "Spawn N agents that each attempt the same task using different approaches. Prompts or models then judge the results in a pairwise fashion using a judging agent until you have a winner."
- It does not say whether losing attempts restart from the winner or are merged into it.
- B.md lists "Restarting everyone from the round's best" as "no advice" across 9 Anthropic pages.
- Source: https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/

## Approaches that keep attempts apart

1. Fully independent attempts, one pick at the end (Cursor, Bernstein, Tournament). Costs about the same as now; an attempt that fails stays failed.
2. Islands with rare migration (AlphaEvolve, CodeEvolve, ShinkaEvolve). CodeEvolve found that too much migration lowers diversity. Too costly for three builders.
3. One best version per approach, MAP-Elites style (GigaEvo).
4. Restart only the failed attempts.
5. Share findings but not code.

Researcher's recommendation: keep each builder on its own branch across phases, restart only a builder whose build failed, and pass the checker's findings as text. It costs about the same as restarting from the best, keeps the three approaches apart, and stays within $50.

Sources: https://arxiv.org/pdf/2510.14150 , https://arxiv.org/pdf/2511.17592v1 , https://composio.dev/content/alphaevolve-evolutionary-agent-from-deepmind , `plans/audit/1207-0a35/B.md`.

## Evidence that attempts stayed different

1. Share of lines the attempts have in common (git diff). Can be gamed by renaming or reformatting.
2. Pairwise CodeBLEU or AST similarity (Sim@K).
3. Files or modules only one attempt touched. Can be gamed.
4. Outputs on the same input, side by side.
5. Which held-out tests each attempt passes or fails.
6. An AI's rating of how different the ideas are (arXiv 2409.03733; predicts the gain from more tries).
7. The judge's stated reasons. Can be gamed.
8. The approach's own artefact still present. Can be gamed.

Researcher's recommendation: shared-line share plus outputs side by side, because both fit a phone screen and can be checked against the code.

Sources: https://arxiv.org/html/2408.14504v1 , https://arxiv.org/pdf/2409.03733 , https://arxiv.org/pdf/2607.02808

## How autopilot seeds builders today

Repo part read 9:54–9:55 PM ET on 2026-12-08. All line numbers are in `skills/autopilot/scripts/autopilot.py` unless a file is named.

- `cmd_round` 1618-1668: with no clean build it calls `best_build` (1698-1711: most checks passed, then fewest open findings, then lowest builder number); 1638 takes that commit and 1652 `reset_branches(st, sha)` points every builder's branch at it.
- `cmd_phase` 1671-1695: 1683-1686 reset every branch to the judge's kept build when the phase is not the last.
- No flag or state key lets a builder keep its own branch. `rounds[]` holds only phase, seed, from, at, carried (1665, 1686).
- Findings sent back (1632-1664): every builder gets the best build's failed checks and open findings, numbered; builder k begins with item `(k-1) % len + 1`; other builds' open findings are listed under "Open on the builds set aside (do not bring these in)" (1646-1648, 1658); written to `findings/b<k>.r<rnd>.md` (1664). The checker prompt lists carried findings (853-863).
- Approaches: `approaches/b<k>.md`; `cmd_start` refuses without one (1456-1457); `job_builder` puts it in every round's prompt under "## Your approach" (772); the start line names the seed, "started from build bN's commit" (768-770).
- Agent-file lines stating the seed behaviour: `agents/builder.md:12-14`, `agents/orchestrator.md:32-33`, `agents/director.md:100`.
- Judge: `job_judge` 926-950 gives DIRECTIVE.md, criteria.md and per clean build `b<k>.diff`, `b<k>.stat`, `b<k>.checks.md`, `b<k>.approach.md`; prompt line 943 says the kept build is where every builder starts; `agents/judge.md:14`, `:23`. Nothing measures how much two builds differ.

## Seeding options judged from run 1207-0a35

The run had 6 rounds over 3 phases, with reseeds after rounds 2, 3 and 5. Every builder's own build passed all its check commands in every round except round 5 (b1 and b2 passed 17 of 18, b3 18). A builder kept on its own branch was never without a passing version.

- (A) Each builder keeps its own branch and gets only its own findings. Changes: drop `reset_branches` in `cmd_round`, write each builder's own findings and failed checks, remove "from" in `job_builder`, rewrite `agents/builder.md:12-14`, `agents/orchestrator.md:33`, the `reseed-choice` fault and its tests. Cost: a weak builder may never become clean.
- (B) Reseed only at phase ends: (A) for rounds, `cmd_phase` unchanged.
- (C) Reseed only builders whose commands failed: in this run, b1 and b2 at round 5 only.
- (D) Keep the top two: needs a ranking from the judge or `best_build` and a new state key.

Researcher's recommendation: A with C as the fallback, because every builder always had a passing version, so the reseeds only made the three builds the same.

Sources: `/home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/state.json`, `results/b*.r*.json`, `checks/b*.r*.md`; `plans/research/autopilot-review-run.md` "## Reseed".

## Where the reports are written

- Report code: constants 59 (SHORT_MAX=60, SCREENS_MAX=10, TITLE_WORDS=8), SCREEN_H 62, PAGE 1815, `title_h` 1843, `line_h` 1847, `fit` 1887, `report_gallery` 1968, `lead_of` 1999, `run_lines` 2005 ("Phase p:" at 2022), `screens` 2053-2154 (stops without a `short` at 2059-2061; "Finding:"/"Note:"/"Left:" 2086-2087; gallery screens 2111-2120; "Fail:"/"Pass:" 2142-2143; "Open notes" 2146), `cmd_report` 2160-2215 (REPORT.md comments 2199-2203).
- Tests: `test/quick/autopilot.bats`; `test/machine/autopilot-report.bats`, `autopilot-phases.bats`, `autopilot-findings.bats`, `autopilot-run.bats`, `autopilot-recover.bats`, `autopilot.bats`. Which assert exact report lines was not read.
- Fault patches in `test/faults/autopilot/`: caps, checker-tests, findings-send-back, judge, merge-wait, phase-seed, reseed-choice; none targets the report. Feature id `autopilot` (`test/features.txt:30`).
- `agents/evaluator.md`: question wording 24 and 37-38 (one question, a dozen words, one short phrase per option); EVAL.md 42-43, 47-50, 150-151; "Unattended run" section 153-166, REPORT.md described at 164-165.
- `test/quick/agent-prompts.bats` names the evaluator. Wiki pages mentioning evaluator.md: `wiki/Glossary-and-FAQ.md`, `wiki/Setting-Up-Claude-Code.md`, `wiki/Workflow.md` (which lines they quote was not read).
- No shared report style file exists; `docs/agent-style.md` (one heading, "# Agent style") is cited only by `agents/planner.md:19`.

## Showing that three builders were worth it

Second pass, read 9:58–9:59 PM ET on 2026-12-08, after the user turned down the eight "show the versions differ" forms. Ranked by how directly each answers "was it worth it this run".

1. Rescue: "The kept version passes 18 of 18 checks. The Template builder's version alone would have passed 16, and $X of the $Y went to it." One existing check run per version. Misleads when every version passes everything. (FunDM, https://arxiv.org/pdf/2610.17175)
2. Best-minus-worst gap: "If the worst version had been kept, 3 checks and 2 hidden tests would fail." No extra cost. Misleads when the checks are weak (AlphaCode: 30% of passing programs were wrong, https://arxiv.org/pdf/2203.07814).
3. Borrowed fixes: "The word-limit fix came from the Test-first builder's findings and the kept version took it." Traced from the findings files. Misleads when all three would have found it anyway.
4. Solo counterfactual: "Built alone, the Schema builder would have finished at round 5 with 2 failed checks, for $18 instead of $54." From stored per-builder results. Misleads because builders shared restarts, so none really worked alone.
5. Forks: "Rubrics: Schema stored rows, Template stored cells. The judge kept rows." An AI read of the diffs, about $0.50. Misleads when trivial forks are dressed up as decisions.
6. Stop rule: "From round 4 on, all three versions passed the same checks and failed the same hidden tests. Phase 3 could have run one builder and saved about $9." From check and test results. Misleads when versions differ on things no test covers. (Adaptive-Consistency, https://arxiv.org/abs/2305.11860, cited from memory, not opened)
7. Surprise: "Only the Test-first builder added a print preview nobody asked for, and it was kept." An AI read. Rewards scope creep.
8. Blind owner pick: "You picked B blind and the judge picked B." Costs the owner's minutes. (Chatbot Arena, https://arxiv.org/abs/2403.04132)
9. History: "Across 4 runs Schema was kept 5 times in 9 phases and Template once. Replace Template." A JSON file across runs. Misleads with few runs. (https://arxiv.org/html/2510.07429v1)
10. Coverage (pass@1 vs pass@k; Monkeys: SWE-bench Lite 15.9% with 1 attempt, 56% with 250, https://arxiv.org/pdf/2407.21787): "At least one of the three got everything right."
11. Oracle vs selected (AlphaCode pass@k vs 10@k): "The judge kept the best one available," or "the judge lost 2 checks by its pick."
12. Unique solves (DEI, ICLR 2025): "Two problems were solved by only one builder."
13. Cost-matched comparison (Monkeys): "Three builders cost $54. One builder given three times as many rounds is the alternative."
14. Ablation removing one builder (Mixture-of-Agents, https://arxiv.org/abs/2406.04692, cited from memory, not opened): "Without the Template builder, nothing kept would change."
15. Pairwise win rate or Elo (Arena); needs many runs.

Researcher's recommendation: 1 and 2 as one screen, 6 on the run screen, 11 and 12 beside them; all use only the run's own check results.

## Other ways to use several builders

Second pass, read 9:58–9:59 PM ET on 2026-12-08, after the user answered the four restart-timing options with "None of these makes sense-- expand your research". Figures come from search summaries, not the full papers, except those marked "on disk" (`plans/research/autopilot-review-outside.md`).

- (a) Compete to the end, pick one. Large Language Monkeys (https://arxiv.org/abs/2407.21787), Trae Agent (https://arxiv.org/html/2507.23370v1). SWE-bench Lite 15.9% with 1 sample, 56% solved by at least one of 250. Cost: N builds. Failure: the pick throws away gains; builds converge. The four restart-timing options all belong here.
- (b) Compete on the design, then build once: cheap plans compete, one builder builds the winner. PlanSearch (https://arxiv.org/abs/2409.03733): LiveCodeBench pass@200 77.0% with diverse plans against 60.6% with repeated sampling; how varied the ideas are predicts the gain. Cost: about 1.2 builds. Failure: a plan can look good and fail once built.
- (c) Divide the work: each builder owns a part. Anthropic C compiler, 16 agents (on disk: R); MetaGPT (https://arxiv.org/pdf/2308.00352). Cost: about 1 build, faster. Failure: MAST (https://arxiv.org/abs/2503.13657) found 14 failure modes and "minimal" gains over one agent.
- (d) One builder plus specialised reviewers or testers. ChatDev (https://arxiv.org/html/2307.07924v5), Amp Oracle (on disk: Z), cross-model review (on disk: AG): one same-model plus one cross-model review caught 56.7% of planted errors against 42.7% for two same-model reviews. Cost: 1.3 to 1.5 builds. Failure: lightweight reviewers add nothing.
- (e) Synthesis: a final session merges the best of N versions. Mixture-of-Agents (https://arxiv.org/abs/2406.04692), Self-MoA (https://arxiv.org/abs/2502.00674), SE-Agent (https://arxiv.org/html/2508.02085v6, up to 55% relative gain on SWE-bench Verified). Cost: N plus 1. Failure: no product merges whole code versions; incompatible architectures will not merge.
- (f) Different model or effort per builder. Aider architect/editor (https://aider.chat/2024/09/26/architect.html); arXiv 2503.00691: mixing models raises code diversity more than temperature. Failure: the weaker model drags the result down.
- (g) Retry only when a build fails (on disk: AH, AI). Gains "often modest", most in the first two rounds. Cost: 1 to 2 builds.
- (h) Builders read the spec differently, to surface ambiguity. ClarifyGPT (https://arxiv.org/abs/2310.10996): MBPP pass@1 70.96% to 80.80%; Ambig-SWE (https://arxiv.org/abs/2502.13069): asking gave up to 74% over not asking. Cost: about 1.2 builds.
- (i) Evolutionary and island designs. Darwin Gödel Machine (https://arxiv.org/abs/2505.22954). Cost: high; needs many generations.
- (j) Debate without sharing code (https://arxiv.org/abs/2503.12029). Gains not uniform; builders herd.
- (k) Branch at key decision points only. DARS (https://arxiv.org/pdf/2503.14269). Cost: about 1.5 builds.

## When rival attempts pay

- They pay with a strong automatic verifier and a wide design space where ideas actually differ; they are wasted when the spec is clear and the model consistent; with a vague spec, asking the user beats sampling.
- What makes attempts differ: different models, different plans; prompt wording alone gives little; restarting from a shared starting point removes the difference (https://arxiv.org/abs/2503.00691, https://arxiv.org/pdf/2610.19157, https://arxiv.org/abs/2510.21513).

## The four strongest designs for a three-builder, three-phase, $50 run

- (b) Design contest, then one build: the user sees three rival designs side by side and one build that got about three times the work.
- (e) Synthesis: one build plus a note on which parts came from which builder.
- (d) One builder plus a tester and a cross-model reviewer: one deeper build and longer finding lists.
- (h) Divergent spec readings: "the builds disagreed on X: pick one."

Researcher's recommendation: (b) with (h)'s disagreement list, because later phases build on earlier ones so only one line of code survives anyway, and diversity is cheapest and best measured at the plan stage.

## The user's earlier words on several builders

Read 9:59 PM ET on 2026-12-08, from `plans/archive/`.

- "I also like the idea of running multiple workers in parallel and then only keeping the best one." (`PLAN-2026-12-05-unattended-workflow.md:4`); same ask: "I want it to be more independent at the cost of more token spend. This is so I can use it while still maintaining an active lifestyle."
- "I like the idea of failed builders being pruned, and new builders being spawned from the passing builder of the last generation" (`PLAN-2026-12-07-hands-off-ends-with-app-shown.md:19`).
- "I;m not happy that the reseed from the best approach was not used here" (`PLAN-2026-12-08-autopilot-runs-in-phases.md:9`).
- "all builders are started fresh at the beginning of each phase so that we keep a cycle of fresh sets of eyes" (same file:16); "We should reseed from the best branch at the end of every round. We should only have multiple rounds if they are needed" (:19); "Builders differ by approach" (:20).
- `ARCHITECTURE.md:47` says a judge "keeps one of two or more" and every builder restarts on the kept or best build; it gives no reason for several builders.

## What three builders bought in the two runs

- Approaches (`agents/director.md:96-100`): one line per builder "so that the builds differ by more than chance", written to `approaches/b<k>.md`, given in every phase and round. Run 1207-0a35: b1 schema-driven, b2 template-first, b3 test-first.
- Judge decisions in 1207-0a35: round 1, 2 clean builds, kept b1 for its one schema file; round 4, 3 clean, kept b3 ("All three builds share nearly all their code, so the tests decided it."); round 6, 2 clean, kept b1 (builds "differ only in how they handle a critic finding that points at the wrong field").
- In the final kept build (f39161f) b1's schema file and hand-written Word writer survive; b2's templates and docx library are gone; b3's test-first idea leaves no file of its own.
- 1207-aa23: no judge ran, all three builders had the same prompt, the first to pass was kept, $8.86 went to builds that were stopped.
- Dollars in 1207-0a35: builders b1 $7.53, b2 $8.63, b3 $8.05; checkers $9.24, $9.13, $10.74; judge $1.01; total $54.32. One builder with its checker: about $16.77 (b1) or $18.79 (b3), not counting extra rounds a lone builder might have needed.
- b1 seeded rounds 2, 3, 4 and was kept at rounds 1 and 6; b3 was kept at round 4 and seeded rounds 5 and 6; b2 was never seed or kept.
- New findings per checker: first 2, second 5, third 8; the third alone found "critic findings silently dropped" in round 5, the only finding that led to a real code fix.
- Round-1 builds differed pairwise by about 1,000–1,400 changed lines in 23 files. After round 4 the set-aside builds were 63 and 69 lines from the kept one; at the end of round 6 about 40 lines in 3 files.
- Lost at resets: b2's templates and docx library (after rounds 2 and 3); b3's real fix of problems 1 and 2 with its 95-line test file (after round 3, redone in round 4); b1's and b2's own driver code after round 5.

Conclusion: three builders bought a real choice in the first round of a phase (builds about 1,000 lines apart) and one real fix from the third checker; after each restart the builds converged and the picks had no substance.

Sources: `/home/jaxon/files/mcps-assignment-creator-3/plans/auto/1207-0a35/` (`JUDGE.md`, `logs/`, `findings/`, `state.json`, branch reflogs), `plans/audit/1207-0a35/A.md:101-122`, `plans/audit/1207-aa23/AUDIT.md:96-98,128,149`.
