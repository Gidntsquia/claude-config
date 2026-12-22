# Anthropic guidance and other systems, second reading (researcher, 2026-12-08, 5:43–5:46 PM ET)

"Was" values are from `plans/research/autopilot-audit-outside.md` (2026-12-07).

## Links

Labels A–K are the last audit's. A page is "read 2026-12-08" only where it was opened today.

- A: https://code.claude.com/docs/en/best-practices (read 2026-12-08)
- B to K: as listed in `plans/research/autopilot-audit-outside.md` (read 2026-12-07; not opened today)
- L: https://www.anthropic.com/engineering/building-effective-agents (2024-12-19; read 2026-12-08)
- M: https://www.anthropic.com/engineering/multi-agent-research-system (2025-06-13; read 2026-12-08)
- N: https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents (2025-11-26; read 2026-12-08)
- O: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents (2025-09-29; read 2026-12-08)
- P: https://www.anthropic.com/engineering/writing-tools-for-agents (2025-09-11; read 2026-12-08)
- Q: https://code.claude.com/docs/en/worktrees (read 2026-12-08)
- R: https://www.anthropic.com/engineering/building-c-compiler (2026-02-05; read 2026-12-08)
- S: https://www.anthropic.com/engineering (post index; read 2026-12-08)
- T: https://docs.grok.com/build/agents-window/configuration/worktrees (cursor.com/docs/configuration/worktrees
  redirects here, HTTP 308; read 2026-12-08)
- U: https://learn.chatgpt.com/docs/cloud (developers.openai.com/codex/cloud redirects here; read 2026-12-08)
- V: https://jules.google/docs/ (read 2026-12-08)
- W: https://docs.devin.ai/ and https://docs.devin.ai/work-with-devin/devin-review (read 2026-12-08)
- X: https://docs.openhands.dev/ (docs.all-hands.dev redirects here; read 2026-12-08)
- Y: https://docs.factory.com/ (docs.factory.ai redirects here; read 2026-12-08)
- Z: https://ampcode.com/manual and https://ampcode.com/news/oracle (2025-07-04; read 2026-12-08)
- AA: https://www.conductor.build/docs/ (read 2026-12-08)
- AB: https://github.com/BloopAI/vibe-kanban (read 2026-12-08)
- AC: https://github.com/smtg-ai/claude-squad (read 2026-12-08)
- AD: https://arxiv.org/abs/2410.20285 (SWE-Search, 2024; read 2026-12-08)
- AE: https://arxiv.org/abs/2501.14723 (CodeMonkeys, 2025; read 2026-12-08)
- AF: https://arxiv.org/html/2502.13138v1 (AIDE, 2025; read 2026-12-08)
- AG: https://arxiv.org/abs/2610.01471 (cross-model review, 2026-10; read 2026-12-08)
- AH: https://arxiv.org/abs/2306.09896 (self-repair, 2023; read 2026-12-08)
- AI: https://arxiv.org/abs/2604.10508 (repair rounds, 2026-04-12; read 2026-12-08)

## Anthropic guidance, by page

- L: voting runs "the same task multiple times to get diverse outputs"; evaluator-optimizer, "one LLM call generates a
  response while another provides evaluation and feedback in a loop"; "include stopping conditions (such as a maximum
  number of iterations)"; agents "pause for human feedback at checkpoints or when encountering blockers".
- M: multi-agent runs use "about 15× more tokens than chats"; "Most coding tasks involve fewer truly parallelizable
  tasks than research."; a single LLM judge call "was the most consistent and aligned with human judgements"; "spawn
  fresh subagents with clean contexts while maintaining continuity through careful handoffs"; effort scales with the
  task.
- N: a feature list in which only a `passes` field may change; "Work on only one feature at a time."; "Each new session
  begins with no memory"; failure mode "Claude marks features as done prematurely."
- O: sub-agents with "clean context windows" return "a condensed, distilled summary".
- P: "We relied on held-out test sets to ensure we did not overfit."
- A: "Give it a cap on turns or spend, and have a person approve the result at the end."; "a person approving the
  merge"; review "by someone who didn't write the code"; "A reviewer that's asked to find problems will always find
  something. If you fix every finding, you end up with extra abstraction layers and tests for cases that can't happen.";
  subagents are "by default the same model … not a smarter answer".
- Q: parallel sessions in worktrees "so changes don't collide"; `-p` runs do not clean up their worktrees.
- R: 16 parallel agents, about 2,000 sessions, just under $20,000; the verifier must be "nearly perfect".
- S: no post since 2026-12-07 bears on this workflow.

## The ten systems opened today

- Cursor best-of-n (T): the same prompt on N models, a worktree each; no automatic checks, "compares runs only"; the
  user picks; "does not merge changes back".
- Codex cloud (U): one task per workspace, the user reviews, a commit or PR "when you're ready"; the page says nothing
  about several attempts.
- Jules (V): the user approves a plan before code changes; no attempt count, verifier or merge rule on the page.
- Devin (W): many tasks in parallel, not several attempts at one; CI and browser testing; Devin Review flags bugs and
  Auto-Fix sends findings to a session; people merge.
- OpenHands (X): "several conversations in parallel"; no repeated attempts, critic or pick rule in the docs.
- Factory (Y): "an orchestrator that runs a team of agents in parallel"; automations for review and QA; the user does
  "review the diff, and merge".
- Amp (Z): the Oracle, a read-only subagent on a different model, reviews while the main model codes; nothing on
  parallel attempts.
- Conductor (AA): parallel agents, each in its own workspace and branch, a "Checks" page; the user reviews and merges.
- vibe-kanban (AB): workspaces on their own branches; humans review diffs, inline comments go back to the agent; humans
  merge; the README says the project "is sunsetting".
- claude-squad (AC): several terminal agents, a worktree each; no checks; the user reviews and commits.
- All ten: none runs automatic checks plus an automatic pick; each leaves the merge to a person.

## The six systems read last time

Not opened today, as read 2026-12-07: B (Anthropic harness), I (Bernstein), Run5 (no URL recorded), Ojeda fan-out
(https://jocheojeda.com/2026/06/18/fanning-out-coding-agents-across-git-worktrees/), D (Tournament), H (agent teams).

## Evidence

- AIDE (AF): improves "the best non-buggy solution"; 16.9% medals on MLE-bench against 4.4% for OpenHands; the greedy
  policy can get stuck in local optima.
- SWE-Search (AD): tree search with a value agent, 23% relative gain on SWE-bench across 5 models.
- CodeMonkeys (AE): picks by vote on model-written tests; 57.4% on SWE-bench Verified.
- Cross-model review (AG): one same-model plus one cross-model review caught 56.7% of planted errors against 42.7% for
  two same-model reviews; a lightweight cross-model reviewer was no better than same-model review.
- Hidden tests (K, read 2026-12-07): bring cheating near 0; over 79% of cheats were edits to tests.
- Repair rounds: AH, gains "often modest" once repair cost is counted; AI, "most gains concentrate in the first two"
  rounds.

## The 14 choices against Anthropic guidance

1. Director with phases: agrees (N, A); B dropped sprints. Was #1: agrees.
2. Three parallel builders: partly agrees (L voting; M says coding parallelizes poorly at 15× tokens).
3. Different approach lines: agrees (D). Was #3 "same directive": differs.
4. Worktrees: agrees (Q).
5. Checks on a clean checkout: agrees (A, R).
6. Checker on a different model: no guidance (A: subagents "not a smarter answer"). Was #9: no guidance.
7. Checker tests kept from the builder: agrees (P).
8. Findings sent back and answered: agrees (L), with A's warning on fixing every finding.
9. Reseed from the round's best: no guidance. Was #6: no guidance.
10. Fresh sessions each phase: agrees (N, M, A).
11. Pairwise judge: agrees (D); M found a single judge call most consistent. Was #7: agrees.
12. Dollar and round caps: agrees (L, A). Was #10.
13. Merge on the user's yes: agrees (A). Was #8 "merge with no review": differs.
14. Label: value report: no guidance (P favours concise output). Was #11: agrees.

Count: 10 agree, 1 partly, 3 no guidance (was 8 agree, 2 differ, 2 no guidance, of 12).

## Choices 3, 6, 7, 9, 11 in other systems

- 3: same as Tournament (D); Cursor (T) and Run5 vary the model; Bernstein (I) and Ojeda send identical attempts.
- 6: same as Amp's Oracle (Z) and Bernstein (I); Devin Review (W) names no model.
- 7: same as Run5's hidden suite; CodeMonkeys (AE) votes on model-written tests; Cursor, claude-squad and Conductor have
  no tests.
- 9: same as AIDE (AF) and SWE-Search (AD); every product ranks once and stops.
- 11: same as Tournament (D) and Ojeda; Bernstein scores; Cursor, Codex and Conductor leave the pick to a person.

## Guidance the system does not follow

1. Effort scaled to the task, 1 builder for simple phases (M, L).
2. Fix rounds capped at about 2 (AI, AH).
3. The checker reports correctness gaps only (A).
4. A test set held back from the checker itself (P).
5. A feature list where only `passes` may change (N).
6. End-to-end testing in a browser where there is a UI (N, B).
7. A strong cross-model checker, or one paired with a same-model review (AG).
8. A check before each run that the parallel cost pays (M, B).

Warned against, and done: fixing and answering every finding (A); 3 builders on coding work (M); long unattended runs
(H, R), which the caps and the merge on the user's yes mitigate.

## Not read

- Codex `--attempts 1-4`: search snippets only; page U does not mention it.
- Amp models page: `WebFetch https://ampcode.com/manual/models-and-subagents` returned 404.
- AlphaEvolve: not looked up.
- Run5: no URL on record.
