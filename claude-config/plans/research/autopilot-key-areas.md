# Key areas to improve in the autopilot system (planner's synthesis, 2026-12-07, about 4:15 PM ET)

Asked for in the eval of 2026-12-07: "I want the planner to synthesize the research for me into key areas to improve".
Drawn from `autopilot-audit-run.md` (the run), `autopilot-audit.md` (the design) and `autopilot-audit-outside.md`
(Anthropic and other systems; link labels A–K are listed there under "Links"). `autopilot.py` is
`skills/autopilot/scripts/autopilot.py`. Nothing here is built.

## 1. Choosing between builds (pruning, judge, identical builders)

- What happened: b1, b2, b3 finished within 65 s of each other; the stop fired 406 s after b1 finished. Saved: $0.
- $8.86 of $13.91 (64%) went to two builds that passed 18 of 18 and were never compared. The judge did not run.
- Cause: the stop is read only after a passer's checker ends (`autopilot.py:1076-1078`); all builders get one prompt (`:643-648`).
- Outside: none of the 6 systems stops at first pass; Bernstein, Run5 and Ojeda wait and rank (I). Anthropic: the same
  model on the same task gives "not a smarter answer" (A); the Tournament pattern has attempts try "different approaches" (D);
  Run5 varies model, temperature and effort.
- Ways out: finish all and rank; prune at a checkpoint during the build; one builder and more only on a failed round;
  make each builder differ.

## 2. Checking (the checker finds something, and it gets fixed)

- What happened: k1 found 0 problems; its 4 notes were acted on by nobody; k2 and k3 were killed mid-session.
- Cause: the checker re-runs the builder's own criteria (`autopilot.py:658`); a note is not a finding, so nothing goes back;
  the builder can edit the files the checks call (only `criteria.json` is frozen, `:251-256`); nothing rates check strength.
- No test shows a checker catching a gamed build; `test/faults/` has no autopilot patch.
- Outside: expect the "early victory problem"; use negative tests and the complete suite (C). Agents "consistently overrate
  their own work"; a skeptical separate evaluator that drives the app worked (B). Read-only tests block test editing and
  hidden tests bring cheating near 0 (K). Bernstein advises a verifier on a different model (I).
- Ways out: notes go back for a fix round; the checker has tests the builder never saw; a different model checks;
  a planted defect proves the checker on each run.

## 3. Improving across rounds (reseed)

- What happened: one round, so reseed was "not exercised".
- Cause: reseed runs only when no build passes (`autopilot.py:1360-1385`); it then puts every branch on one commit
  (diversity loss, `hands-off-systems.md:32`); rounds have no cap (`autopilot.py:11`).
- Outside: sequential attempts with error feedback and full tests matched parallel ones for 2 of 3 models (J).
- Ways out: a second round from the best build whenever it has open notes; a second round on every run; keep it as the
  failure path and prove it in a run made to fail.

## 4. Sign-off and limits (where Anthropic guidance differs)

- Differs: merge with no review; guidance is "a person approving the merge" and "protect main with a GitHub branch rule" (A).
- Differs: three builders on one directive (A, D); see area 1.
- Advised and absent: a cost cap (`--max-budget-usd`, F) and a round cap; runaway spend is on record
  (`autonomous-workflow.md:47`). `--bare` is recommended for scripts (F).
- Agrees on 8 of 12 choices; see "Per design choice" in `autopilot-audit-outside.md`.

## 5. What the report tells (left-out costs and repeated work)

- Left out of the $13.91: k2 and k3 (about $1.37), the director, orchestrator and evaluator sessions, the model calls of
  live checks c13, c16, c17, k1's live run and 4 gallery runs. "2 stopped" hides that both had passed 18 of 18.
- Repeated: the same 18 commands ran 7 times (1,608 s); 588 s of steps ran in sequence after b1 finished.
- Mismatch: interactive tokens reported 418,500, recomputed 443,788.

## 6. Proof that each part does its job

- Only the pass path ran: stop, reseed, judge and send-back have never been seen working with a real model.
- Every autopilot test uses the stand-in claude; no fault patch exists. Anthropic: "stress-test each harness component" (B).
- Ways out: a proof run built so that each part must fire; fault patches per part; a line per part in the run's report
  saying whether it fired.

## 7. Agent files (smaller)

- Agent-style rules broken: R2, R3, R6, R8 (`autopilot-audit.md`, "Agent-style rules broken").
- The finding format differs between `agents/checker.md:26` and `autopilot.py:679`.
