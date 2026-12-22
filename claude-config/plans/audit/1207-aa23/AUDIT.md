<!-- audit of autopilot run 1207-aa23: one phone screen per part; numbers from recompute.py -->

<!-- part -->
# AUDIT 1207-aa23 - 1 of 16
## Aims
- Answer: partly
- Asked: "Did we succeed in our aims?"
- Run: 1207-aa23 (was 1206-ebd5)
- Builder: b1, b2, b3
- Checker: k1, k2, k3
- Check: c1 to c18
- Dollars: $13.91 (was $13.12)
- Why: 18 checks against 13, and a self-check per builder
- Tokens: 20.93 million (was 18.55 million)
- Why: more job tokens; k2 and k3 add 1.55 million
- Mismatch: tokens reported 20,904,588, recomputed 20,929,876
- Mismatch: interactive tokens reported 418,500, recomputed 443,788
- Asking: 815 s (was 2,100 s)
- Why: 5 menus against 7
- Waiting: 25 s (was 7,260 s)
- Why: orchestrator started at once, not at 12 AM
- Working: 1,886 s (was 1,740 s)
- Why: 18 checks, three of them live
- Wall: 2,727 s (was 11,700 s)
- Why: the waiting
- Start without me: happened, waiting 25 s
- Checks that don't depend on chance: partly, c13 c16 c17 call the model
- Stop at first pass: happened, saved $0
- Reseed from the best: not exercised

<!-- part -->
# AUDIT 1207-aa23 - 2 of 16
## The app
- Answer: yours, from the gallery
- Asked: "Did we succeed in our aims?"
- Aim: "Is the merged app actually good"
- Gallery folder: /home/jaxon/files/mcps-assignment-creator-2/plans/auto/1207-aa23/gallery
- Item: 1 of 4
- Input: /mcps-assignment grade 7 lab on cell membranes
- Output: lab, unit Cellular Structure and Processes, 5 files
- Pictures: 1-p1.png to 1-p4.png
- Item: 2 of 4
- Input: /mcps-assignment grade 6 worksheet on the water cycle
- Output: worksheet, unit Atmospheric Phenomenon, 5 files
- Pictures: 2-p1.png, 2-p2.png
- Item: 3 of 4
- Input: /mcps-assignment grade 8 quiz on forces and motion
- Output: teacher page, unit Energy, Forces, and Motion, 5 files
- Pictures: 3-p1.png, 3-p2.png
- Item: 4 of 4
- Input: /mcps-assignment grade 8 CER on why the Moon has phases
- Output: CER task, unit A Voyage through Space, 5 files
- Pictures: 4-p1.png, 4-p2.png

<!-- part -->
# AUDIT 1207-aa23 - 3 of 16
## The app (continued)
- Checks: 18 of 18 on main
- c1: Tests pass
- c2: Skill and critic agent files exist
- c3: MCPS policy rules stored with sources
- c4: Grade 6-8 science units with NGSS codes
- c5: Clean fixtures pass validator and flagger
- c6: Validator rejects an over-long field
- c7: Flagger catches AI-sounding wording
- c8: Renders HTML and Word files for all four types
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
# AUDIT 1207-aa23 - 4 of 16
## Pruning
- Answer: no, it ran as written and saved nothing
- Asked: "Did the pruning work properly?"
- b1 finished: 1:56:23 PM ET
- b2 finished: 1:57:10 PM ET
- b3 finished: 1:57:28 PM ET
- k1 verdict: pass, 2:03:01 PM ET
- Stop: 2:03:09 PM ET, 406 s after b1 finished
- b2 spent before the stop: $4.55, 1,352 s
- b3 spent before the stop: $4.32, 1,374 s
- b2 had finished: 360 s before the stop
- b3 had finished: 341 s before the stop
- Saved: $0
- Rule: autopilot.py:1076-1078, agents/orchestrator.md:30
- Rule says: others stop once one passes commands and checker
- autopilot.py: skills/autopilot/scripts/autopilot.py
- Stopped builds passed: b2 18 of 18, b3 18 of 18
- Still checkable: branches auto/1207-aa23/b2, b3
- Judge: did not run
- Run's report said: 2 stopped

<!-- part -->
# AUDIT 1207-aa23 - 5 of 16
## Checkers
- Answer: not exercised
- Asked: "Did the checkers actually find any issues with the builders work, and did the builders fix those things?"
- Findings: 0
- Verdict: pass
- Sent back: none
- Rounds: 1
- Note: "CER rubric overflows on narrow screens"
- Note: "c17 teacher page not captured"
- Note: "Policy text not checked against the PDFs"
- Note: "Old files stay on a failed run"
- Notes acted on: none
- Checker ran: diff stat, live generate, validate, flag, npm test
- Checker also ran: Chromium screenshot, critic fixture, PDF download, docx check
- Clean checkout: yes
- k1 spent: $0.89, 126 s, 28 tool calls
- k2, k3: killed at 2:03 PM ET, about $1.37 not in the report (estimate)
- k2, k3 tool calls before the kill: 26, 28
- Gamed build caught: not tested, no build failed

<!-- part -->
# AUDIT 1207-aa23 - 6 of 16
## Inefficiencies
- Answer: yes, 5
- Asked: "Do you notice any inefficiencies?"
- Waste 1: two discarded builds, $8.86, 64% of $13.91
- Waste 2: same 18 commands ran 7 times, 1,608 s
- Waste 3: k2 and k3 unreported, about $1.37
- Waste 4: steps in sequence after b1 finished, 588 s
- Waste 5: asking, 815 s, 17 questions in 5 menus
- Left out of the $13.91: director session, 272,623 tokens
- Left out of the $13.91: orchestrator session, 171,165 tokens
- Left out of the $13.91: evaluator session, 317,193 tokens
- Left out of the $13.91: k2 and k3, 1.55 million tokens
- Left out of the $13.91: model calls of live checks c13, c16, c17
- Left out of the $13.91: k1's live run and 4 gallery runs
- Left out of the wall time: gallery and report, 110 s
- Not a waste: cache reads are 96% of builder tokens
- Not a waste: orchestrator session used 171,165 tokens

<!-- part -->
# AUDIT 1207-aa23 - 7 of 16
## Design
- Answer: partly
- Asked: "Does the system make sense?"
- Judge: stop fires on the first passer, autopilot.py:1076
- Three builders: all get the same prompt, autopilot.py:643
- Stop rule: read only after a checker ends, autopilot.py:1076
- Checker: re-runs the builder's own criteria, autopilot.py:658
- Rounds: no end, an impossible criterion loops, autopilot.py:1082
- Reseed: every branch reset to one commit, autopilot.py:1360
- Tests with a real model: none
- Fault patches: none
- Rules broken: R2, R3, R6, R8
- File against script: finding format differs, checker.md:26, autopilot.py:679
- Left to nobody: rating the strength of each check

<!-- part -->
# AUDIT 1207-aa23 - 8 of 16
## Anthropic guidance
- Answer: 8 agree, 2 differ, 2 no guidance
- Asked: "Does the system align with our research on AI agents, additional online research on other similar systems, and the latest Anthropic guidance?"
- 1 Criteria settled up front: agrees, A, read 2026-12-07
- 2 Steps in one script: agrees, B, read 2026-12-07
- 3 Three builders, same directive: differs, A D, read 2026-12-07
- 4 Builder self-check: agrees, A B, read 2026-12-07
- 5 Fresh read-only checker: agrees, C, read 2026-12-07
- 6 Stop at first pass, reseed: no guidance, A to H, read 2026-12-07
- 7 Pairwise judge: agrees, D, read 2026-12-07
- 8 Merge with no review: differs, A, read 2026-12-07
- 9 Opus for builder, checker, judge: no guidance, E, read 2026-12-07
- 10 Permissions up front, caps optional: agrees, A F, read 2026-12-07
- 11 Gallery and Label: value screens: agrees, A, read 2026-12-07
- 12 Evaluator waits for the user: agrees, A, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 9 of 16
## Anthropic guidance (continued)
- On 3: "not a smarter answer", A, read 2026-12-07
- On 8: "a person approving the merge", A, read 2026-12-07
- On 4: agents "consistently overrate their own work", B, read 2026-12-07
- Links: A to K
- A: https://code.claude.com/docs/en/best-practices, no date shown, read 2026-12-07
- B: https://www.anthropic.com/engineering/harness-design-long-running-apps, dated 2026-03-24, read 2026-12-07
- C: https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them, dated 2026-01-23, read 2026-12-07
- D: https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/, dated 2026-06-02, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 10 of 16
## Anthropic guidance (continued)
- E: https://code.claude.com/docs/en/sub-agents, no date shown, read 2026-12-07
- F: https://code.claude.com/docs/en/headless, no date shown, read 2026-12-07
- G: https://code.claude.com/docs/en/changelog, dated 2026-12-01 to 2026-12-04, read 2026-12-07
- H: https://code.claude.com/docs/en/agent-teams, no date shown, read 2026-12-07
- I: https://docs.bernstein.run/en/latest/concepts/best-of-n/, no date shown, read 2026-12-07
- J: https://arxiv.org/html/2604.05868v1, dated 2026-04-07, read 2026-12-07
- K: https://arxiv.org/html/2510.20270v1, dated 2025-10-23, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 11 of 16
## Other systems
- Answer: none of 6 stops at first pass or merges alone
- Asked: "Does the system align with our research on AI agents, additional online research on other similar systems, and the latest Anthropic guidance?"
- System 1: Anthropic planner, generator, evaluator, B, read 2026-12-07
- Attempts: 1, B, read 2026-12-07
- Differ by: not applicable, B, read 2026-12-07
- Verifier: separate evaluator drives the app with Playwright, B, read 2026-12-07
- Pick: none, B, read 2026-12-07
- Merge: not described, B, read 2026-12-07
- System 2: Bernstein best-of-N, I, read 2026-12-07
- Attempts: up to 5, worktrees, I, read 2026-12-07
- Differ by: nothing by default, I, read 2026-12-07
- Verifier: cross-model verifier advised, I, read 2026-12-07
- Pick: score of tests, lint, judge, runtime, I, read 2026-12-07
- Merge: the caller, I, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 12 of 16
## Other systems (continued)
- System 3: Run5CodingAgentsInParallel, no address recorded, read 2026-12-07
- Attempts: 5, worktrees, no address recorded, read 2026-12-07
- Differ by: model, temperature, effort, no address recorded, read 2026-12-07
- Verifier: hidden 20-case suite outside the repo, no address recorded, read 2026-12-07
- Pick: rank by hidden tests, no address recorded, read 2026-12-07
- Merge: a flag or the user's word, no address recorded, read 2026-12-07
- System 4: Joche Ojeda fan-out, no address recorded, read 2026-12-07
- Attempts: 3, worktrees, no address recorded, read 2026-12-07
- Differ by: nothing, no address recorded, read 2026-12-07
- Verifier: tests eliminate first, no address recorded, read 2026-12-07
- Pick: human, or pairwise judge by majority vote, no address recorded, read 2026-12-07
- Merge: a human approves, no address recorded, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 13 of 16
## Other systems (continued)
- System 5: Claude Code Tournament, D, read 2026-12-07
- Attempts: N, D, read 2026-12-07
- Differ by: the approach, D, read 2026-12-07
- Verifier: adversarial verification, a separate pattern, D, read 2026-12-07
- Pick: pairwise until one wins, D, read 2026-12-07
- Merge: not stated, D, read 2026-12-07
- System 6: Claude Code agent teams, H, read 2026-12-07
- Attempts: 3 to 5, no worktrees, H, read 2026-12-07
- Differ by: the task, H, read 2026-12-07
- Verifier: hooks, H, read 2026-12-07
- Pick: none, H, read 2026-12-07
- Merge: interactive only, H, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 14 of 16
## Other systems (continued)
- Choice 3 Same as: Bernstein, Ojeda, I, read 2026-12-07
- Choice 3 Unlike: Run5, Tournament, D, read 2026-12-07
- Choice 6 Same as: none, B D H I, read 2026-12-07
- Choice 6 Unlike: Bernstein, Run5, Ojeda wait and rank, I, read 2026-12-07
- Choice 8 Same as: none, B D H I, read 2026-12-07
- Choice 8 Unlike: Bernstein, Run5, Ojeda leave the merge to a person, I, read 2026-12-07
- Evidence: parallel sampling beat sequential on LiveCodeBench, J, read 2026-12-07
- Evidence: read-only tests block test editing, K, read 2026-12-07

<!-- part -->
# AUDIT 1207-aa23 - 15 of 16
## Other systems (continued)
- Our research: 7 warnings not followed, 1 addressed
- Not followed: no round cap, hands-off-systems.md:35
- Not followed: no cost or turn cap by default, autonomous-workflow.md:47
- Not followed: builder can edit what the checks call, hands-off-systems.md:35
- Not followed: reseed puts every branch on one commit, hands-off-systems.md:32
- Not followed: judge rarely sees the builds, autonomous-workflow.md:34-41
- Not followed: nothing rates check strength, mcps-run-review.md:57-59
- Not followed: model checks pass on 2 of 3 runs, mcps-run-review.md:38
- Addressed: the idle wait of run 1206-ebd5, agents/director.md:58-59
- Research folder: plans/research
- Named, not read: Cursor best-of-n, Codex cloud, Jules, Devin, OpenHands, Factory, Amp, Conductor, vibe-kanban, claude-squad

<!-- part -->
# AUDIT 1207-aa23 - 16 of 16
## Proposed changes
- Asked: "Do you notice any inefficiencies? Does the system make sense?"
- 1: Stop others when a build passes its commands, or judge all, autopilot.py:1075-1078
- 2: Make builders differ, or default to 1 builder, autopilot.py:643-648
- 3: A person approves the merge, or main is protected, autopilot.py:771
- 4: Freeze files the checks call; add a check-gaming fault patch, autopilot.py:251-256
- 5: A default round cap and cost cap, autopilot.py:11
- 6: Report shows what it leaves out, autopilot.py:1728
- 7: Checker notes go to an owner, agents/orchestrator.md
- 8: Run each check once per build; gallery beside main checks, autopilot.py:340
- 9: Script's finding format matches checker.md:26, autopilot.py:679
- 10: Rate check strength when the checks are tried, autopilot.py:1145
- Open from last eval: test/run --only autopilot not run by the evaluator
- Built: none
