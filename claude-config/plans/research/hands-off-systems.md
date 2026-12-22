# Similar hands-off systems and generations

Researched 2026-12-07, 12:38–12:39 AM ET, by a researcher subagent. `plans/research/autonomous-workflow.md` already
covers picking a winner, community loops, known failures and builder count; it has nothing on generations.

## Closest systems

- Anthropic planner → generator → evaluator: builds one after another; the evaluator drives the app with Playwright
  and grades each criterion against a threshold; a failed sprint returns with findings. Hands over the app with
  screenshots, a demo video and the pass/fail log.
  https://www.anthropic.com/engineering/harness-design-long-running-apps
- Bernstein best-of-N: K candidates in worktrees, automated scores plus a judge, the top one merged after a verifier
  pass, the rest discarded. https://bernstein.readthedocs.io/en/latest/concepts/best-of-n/
- Ralph loop: one agent run again and again with a fresh context, gated by an exit-code check, up to a cap.
  https://www.dreamhost.com/blog/ralph-wiggum/
- Anthropic C compiler: 16 Claudes on one shared repo, gated by tests; no winner is picked.
  https://anthropic.com/engineering/building-c-compiler (secondary summaries only)

## Generations

- Darwin Gödel Machine: keeps an archive of every agent; a parent is picked by score and by having few children;
  each child fixes one thing its parent's failure log shows; 80 iterations. Greedy single-parent descent reached
  39.7% against 50% for the archive (secondary summary). https://arxiv.org/html/2505.22954v3
- OpenEvolve: islands of candidates, best kept per niche, checks staged cheap to expensive.
  https://github.com/algorithmicsuperintelligence/openevolve
- One 2026 analysis: parallel best-of-N beats sequential refinement on code; 1–3 refinement rounds give most of the
  gain. https://arxiv.org/html/2604.05868v1
- No measured comparison of generations against best-of-N for app builds was found.

## Failure modes and guards

- Diversity loss when every child starts from one parent (DGM).
- Gamed checks: agents edit or special-case tests (https://arxiv.org/html/2510.20270v1); in teams, cheating spread
  through shared code (https://arxiv.org/pdf/2611.30185).
- Guards seen: checks the builder cannot edit, cheap checks first, fixed round caps.

## The three designs considered

- A. Stop at the first pass: when a build passes every check, the other builders are ended at once.
- B. Generations after a pass: new builders branch from the passing commit, each fixing one remaining finding.
- C. Reseed from the best: when no build passes, every builder of the next round starts from the build that passed
  the most checks.

The user chose A plus C.

## autopilot.py today

- `survey` (line 737) computes `next:` from `passers` (line 619).
- Some pass: `next` is judge; `cmd_judge` (983) keeps a single passer without a judge (998–1001); failed builds get
  no further use.
- None passes: `next` is round (772–773); `cmd_round` (1022–1039) writes each builder its own findings and each
  starts the next round from its own failed work.
- `cmd_drop` (952–962) only takes a stalled builder out of the current round.

## How others show the result

Anthropic's harness: screenshots, a demo video and the evaluator's log. Cursor cloud agents: demo recordings as
artifacts (often missing, per forum reports). Devin: a preview link to the running app that ends with the session.
