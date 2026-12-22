# Research: autopilot against Anthropic guidance and other systems (all pages read 2026-12-07, about 3 PM ET)

Written by the planner from the researcher's reply. Only pages opened that day are listed as read.

## Links

- A: https://code.claude.com/docs/en/best-practices (no date shown)
- B: https://www.anthropic.com/engineering/harness-design-long-running-apps (2026-03-24)
- C: https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them (2026-01-23)
- D: https://claude.dev/blog/a-harness-for-every-task-dynamic-workflows-in-claude-code/ (2026-06-02)
- E: https://code.claude.com/docs/en/sub-agents
- F: https://code.claude.com/docs/en/headless
- G: https://code.claude.com/docs/en/changelog (2.1.334 to 2.1.337, 2026-12-01 to 12-04)
- H: https://code.claude.com/docs/en/agent-teams
- I: https://docs.bernstein.run/en/latest/concepts/best-of-n/ (no date shown)
- J: https://arxiv.org/html/2604.05868v1 (2026-04-07)
- K: https://arxiv.org/html/2510.20270v1 (ImpossibleBench, 2025-10-23)
- Run5CodingAgentsInParallel and the Joche Ojeda fan-out post (2026-06-18): opened; the researcher's reply gave no address for either.

## Old research links

All 19 links in `autonomous-workflow.md` and `hands-off-systems.md` answer HTTP 200 (3:01 PM ET); bernstein.readthedocs.io redirects to docs.bernstein.run. Re-read: B, D, I. The other cited links were only checked for an answer, not re-read.
Changes that matter: B now says the sprints were dropped with Opus 4.6, the evaluator ran once at the end, and to "stress-test each harness component". I: no orchestration code builds the runner yet, the judge is optional, merging is the caller's; the old file's "the top one merged after a verifier pass" overstates it. D: the Tournament pattern has N agents try "different approaches".

## Anthropic guidance

- Multi-agent (C): parallel agents buy "thoroughness, not speed" at "3-10x more tokens"; start simple.
- Verifier (C): a separate blackbox verifier helps; expect the "early victory problem" (one or two tests, then success); the fix is concrete criteria, negative tests and the complete suite.
- Subagents (A): "by default it's the same model … on the same task. You get parallelism or a fresh pair of eyes out of it, but not a smarter answer."
- Unattended runs (A): five questions first; the fifth is "who signs off? … a person approving the merge"; "protect main with a GitHub branch rule".
- Frontmatter (E): model precedence is per-call, frontmatter, `CLAUDE_CODE_SUBAGENT_MODEL`, the parent's; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` overrides all.
- Headless (F): `--permission-prompts none` for unattended runs; `--bare` recommended for scripts and "will become the default for `-p`"; `--max-budget-usd`; JSON output has `total_cost_usd`.
- Changelog (G): since 2.1.337 a `-p` run exits 1 with `is_error` when auto mode could not check an action; 2.1.335 fixed several worktree agents failing when started at once; 2.1.334 fixed worktrees starting from the wrong branch.
- Self-rating (B): agents "consistently overrate their own work"; a skeptical separate evaluator was "far more tractable".
- Not re-read: prompt wording for the current models.

## Native features

- Dynamic workflows (D): `agent()` with `isolation: worktree|remote`, `parallel()`, a Tournament pattern judged pairwise. This install's settings deny `Workflow`.
- Agent teams (H): experimental, interactive only, 3-5 teammates, `TeammateIdle` and `TaskCompleted` hooks can block a "done"; "Letting a team run unattended for too long increases the risk".
- Subagent `isolation: worktree`, `/goal`, `/verify`, cloud `/schedule` routines (A).

## Other systems

| System | Attempts | What differs between them | Who verifies | Pick | Merge |
|---|---|---|---|---|---|
| Anthropic planner/generator/evaluator (B) | 1 | n/a | separate evaluator drives the app with Playwright | none | not described |
| Bernstein best-of-N (I) | up to 5, worktrees | nothing by default | cross-model verifier advised | score: tests 0.5, lint 0.2, judge 0.2, runtime 0.1; no early stop | the caller |
| Run5CodingAgentsInParallel | 5, worktrees | model, temperature, effort | hidden 20-case suite outside the repo | rank by hidden tests | `--merge` or the user's word |
| Joche Ojeda fan-out | 3, worktrees | nothing | tests eliminate first | human, or pairwise judge with shuffled order and majority vote | a human approves |
| Claude Code Tournament (D) | N | the approach | adversarial verification is a separate pattern | pairwise until one wins | not stated |
| Claude Code agent teams (H) | 3-5, no worktrees | the task | hooks | none | interactive only |

Named in search results, no page opened: Cursor best-of-n, Codex cloud, Jules, Devin, OpenHands, Factory, Amp, Conductor, vibe-kanban, claude-squad.

## Evidence

- Parallel against retries (J): "parallel sampling is consistently better than sequential" on LiveCodeBench; with error feedback and full tests, sequential matched parallel for 2 of 3 models; no numbers in the text.
- Test gaming (K): GPT-5 cheats on 54% and 76% of two task sets; Claude models cheat mainly by editing tests (over 79% of their cheats); read-only tests block that; hidden tests bring cheating near 0.
- Not found: numbers on LLM-judge reliability or verifier catch rate.

## Per design choice

| # | Choice | Anthropic | Others |
|---|---|---|---|
| 1 | Criteria settled up front | agrees (A) | same: Ojeda, Run5, harness; Run5 adds hidden tests |
| 2 | Steps in one script | agrees (B) | same: Bernstein, Run5, Ojeda |
| 3 | 3 builders, same directive | differs (A, D) | Run5 and Tournament vary each attempt; Bernstein and Ojeda do not |
| 4 | Builder self-check | agrees, with a warning (A, B) | Run5 and Ojeda decide by tests the builder cannot edit |
| 5 | Fresh read-only checker | agrees (C) | harness drives the UI; Run5 hidden suite; Bernstein cross-model |
| 6 | Stop at first pass, reseed | no guidance | none stops at first pass; all wait and rank |
| 7 | Pairwise judge | agrees (D) | Bernstein optional, weight 0.2; Ojeda after tests |
| 8 | Merge with no review | differs (A) | none merges alone by default |
| 9 | Opus for builder, checker, judge | no guidance (E) | Run5 mixes models; Bernstein advises a different verifier model |
| 10 | Permissions up front, caps optional | agrees; caps advised (A, F) | not stated |
| 11 | Gallery and Label: value screens | agrees (A) | harness: screenshots and log; Run5: scoreboard |
| 12 | Evaluator waits for the user | agrees (A) | Ojeda and Run5 end with a human pick |

## What others do about the weak points

- Identical builders: vary model, temperature or effort (Run5) or the approach (Tournament).
- Late stop: rank all at the end (Bernstein, Ojeda).
- Checker re-runs the builder's criteria: hidden tests (Run5), read-only tests (K), cross-model verifier (Bernstein), driving the UI (B), negative tests and the full suite (C).
- Judge never runs: score every candidate (Bernstein) or rank the survivors (Ojeda).
- Unreviewed merge: a flag or the user's word (Run5), human approval (Ojeda, A), a branch rule.
