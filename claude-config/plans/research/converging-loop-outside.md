# Converging build-judge-revise loops: Anthropic's guidance and outside practice

Answers: Best practices for a worker/judge revise-until-pass loop: Anthropic's evaluator-optimizer and harness advice, judge calibration, Claude Code /goal and Stop hooks, stop rules, failure modes, research on when refinement stops helping.

Researched 2026-12-12, about 9:27 AM ET, by the researcher (external tier). Earlier files cover best-of-N builders: `autonomous-workflow.md`, `hands-off-systems.md`, `autopilot-review-outside.md`, `autopilot-audit-outside.md`.

## Anthropic: evaluator-optimizer

"Building effective agents" (2024-12-19), https://www.anthropic.com/engineering/building-effective-agents
- "one LLM call generates a response while another provides evaluation and feedback in a loop"; "particularly effective when we have clear evaluation criteria, and when iterative refinement provides measurable value".
- "The two signs of good fit are, first, that LLM responses can be demonstrably improved when a human articulates their feedback; and second, that the LLM can provide such feedback."
- "include stopping conditions (such as a maximum number of iterations)".

## Anthropic: harness design for long-running work

"Harness design for long-running application development" (2026-03-24), https://www.anthropic.com/engineering/harness-design-long-running-apps
- Agents "reliably skew positive when grading their own work"; a separate evaluator is "still an LLM that is inclined to be generous towards LLM-generated outputs". Separation helps without removing leniency.
- Criteria fixed up front (design quality, originality, craft, functionality); "Each criterion had a hard threshold".
- The evaluator was calibrated with "few-shot examples with detailed score breakdowns", which reduced score drift; its prompt was tuned over several rounds by reading its logs.
- Runs took 5-15 iterations; scores "improved over iterations before plateauing"; the author regularly preferred a middle iteration over the last.
- The generator refines when scores trend well and pivots to a different approach otherwise.
- The evaluator is "worth the cost when the task sits beyond what the current model does reliably solo"; inside that range it "became unnecessary overhead". $9 solo against $200 for the harness.

Already on disk, not re-read: effective-harnesses (2025-11-26), multi-agent-research-system (2025-06-13; a single judge call was most consistent), building-multi-agent-systems (2026-01-23; the "early victory problem"), best-practices ("A reviewer that's asked to find problems will always find something").

## Anthropic: judges and graders

"Demystifying evals for AI agents" (2026-01-09), https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- "vague rubrics produce inconsistent judgments"; grade "each dimension with an isolated LLM-as-judge rather than using one to grade all dimensions"; give the judge "a way out, like … return 'Unknown'".
- "LLM-as-judge graders should be closely calibrated with human experts."
- "grade what the agent produced, not the path it took"; "Make your graders resistant to bypasses or hacks".
- Scoring can be weighted, binary (all graders must pass) or a hybrid.

Docs, https://platform.claude.com/docs/en/test-and-evaluate/develop-tests: "Generally best practice to evaluate with a different model from the one used to generate the evaluated output". Unverified: the exact wording of that page's LLM-grading tips (the fetch read only the first 100,000 of about 152,000 characters).

## Claude Code pieces a loop could use

- `/goal [condition|clear]` (https://code.claude.com/docs/en/goal): keeps Claude working across turns until the condition holds; "a wrapper around a session-scoped prompt-based Stop hook". After each turn the small fast model (Haiku by default) answers not yet met (its reason becomes guidance), met, or impossible. The evaluator "does not call tools" and judges only the transcript. A round cap is written into the condition ("or stop after 20 turns"). Works with `claude -p "/goal …" --permission-mode auto`. Skipped while a subagent runs.
- Stop and SubagentStop hooks (https://code.claude.com/docs/en/hooks): block with exit code 2 or `{"decision":"block","reason":…}`; the reason is fed back. Input has `stop_hook_active`, `last_assistant_message`, `background_tasks`. After 8 continuations in a row the turn ends anyway (`CLAUDE_CODE_STOP_HOOK_BLOCK_CAP` raises it; any tool call resets the count). Hook types include `prompt` (one model call) and `agent` (a subagent with Read, Grep, Glob; experimental).
- `/loop [interval] [prompt]` reruns a prompt on a time interval, not toward a condition.
- The `ralph-loop` plugin (anthropics/claude-plugins-official): a Stop hook that re-feeds the same prompt; `/ralph-loop "<prompt>" --max-iterations N --completion-promise "DONE"`; for "well-defined projects with clear success criteria".

## Anthropic: prompting current models

- General guide (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices): self-correction is "the most common chaining pattern": "generate a draft → have Claude review it against criteria → have Claude refine based on the review", "Each step is a separate API call". "Tests are there to verify correctness, not to define the solution. … Do not hard-code values".
- Opus 5 page (https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-opus-5): remove instructions such as "use a subagent to verify", which "cause over-verification"; "do not use subagents to verify or double-check your own work". It has "effective writer-verifier patterns". In review prompts "only report high-severity issues" makes it report less, so "ask it to report everything and filter in a separate pass".

## Outside Anthropic

- Ralph Wiggum loop: one agent rerun fresh on the same prompt, ended by a promise string or iteration cap; false finishes reported (ralph-claude-code #224).
- OpenAI Agents SDK `examples/agent_patterns/llm_as_a_judge.py`: judge returns `score: pass|needs_improvement|fail` plus `feedback`, appended as a user message; `max_rounds = 3`. Prompt: "Never give it a pass on the first try", "do not go for perfection".
- Google ADK `LoopAgent`: critic then refiner; the refiner calls `exit_loop` on a fixed phrase, `max_iterations` as backstop.
- "Spontaneous Reward Hacking in Iterative Self-Refinement" (2024-07), https://arxiv.org/abs/2407.04549: evaluator ratings rise while human-judged quality stalls or falls; worse when both roles are the same model and share context.
- "Pride and Prejudice" (2024), https://arxiv.org/abs/2402.11436: self-bias grows over refine rounds; accurate external feedback reduces it.
- "Judging the Judges", https://arxiv.org/html/2406.07791v9: position bias is strongest when the candidates are close in quality.
- "Another Turn, Better Output?" (2025-09), https://arxiv.org/abs/2509.06770: vague "improve it" feedback plateaus or lowers correctness after a few turns; targeted steering moves the intended quality; code gains come early.
- "Feedback Friction" (2025-06; snippet only), https://arxiv.org/html/2506.11930v2: plateau within about 10 iterations.
- ReLook (2025-10; snippet only), https://arxiv.org/pdf/2510.11498: revisions can score below the previous one; accept a revision only if it beats the best so far.
- Unverified (described from memory, pages not opened): Reflexion (https://arxiv.org/abs/2303.11366), Self-Refine (https://arxiv.org/abs/2303.17651), PoLL judge panels (https://arxiv.org/abs/2404.18796).

## A. Which loop design fits one worker and a separate judge

Options: single judge; panel or one judge per dimension; pairwise against the best so far; pass/fail per criterion with hard thresholds; executable checks plus a judge. Researcher's recommendation: a per-criterion pass/fail judge in its own `claude -p` or subagent context, calibrated on known-bad examples, with cheap executable checks first and a "better than the best so far?" check before a revision is accepted, because absolute scores drift and same-context judging is gamed.

## B. What makes it converge

- Feedback: targeted fault lists, one finding per criterion.
- Memory: the best version kept and a revision accepted only if it beats it; a log of past faults.
- Stop rules, all of: every hard threshold met; a round cap (Anthropic and OpenAI examples use 3; most gains in rounds 1-3; plateau by about 10); a no-improvement cap; a person signing off.
- The worker pivots when scores stall.

Researcher's recommendation: a cap of 3-5 rounds plus 2 rounds without improvement, then the user decides. Note: the terminal-pet loop passed at round 12 with no cap and 7 discarded rounds (`capybara-loop-review.md`), so a 3-5 cap would have ended it at score 11-12 of 15.

## C. Failure modes and countermeasures

- Lenient judge: few-shot calibration, hard thresholds, tuning from its logs.
- Score drift: anchors; pairwise in place of absolute scores.
- Gaming: separate context and model; checks the worker cannot edit; "do not hard-code".
- Overfitting to the rubric: held-out checks; a blind step.
- Regressions: best-so-far acceptance; rerun the full checks.
- Reviewer always finds something: cap findings, fix correctness gaps only.
- Cost: round and budget caps (`--max-budget-usd`, max iterations).

## D. Anthropic's advice taken together

Use the loop only when criteria are clear and human feedback would improve the output; keep the judge separate; fix per-criterion hard thresholds up front; calibrate the judge against your own judgement; read its transcripts; grade outcomes; cap iterations; have a person sign off. `/goal` and Stop hooks are the built-in loop, but the `/goal` evaluator is Haiku and cannot run tools or see images, so a subjective or visual judge needs its own `claude -p` or subagent. Not worth it when the task is within what the model does reliably alone; harness runs cost about 20x a solo run. On Opus 5, do not ask the worker to verify itself or spawn its own verifier subagents.

Researcher's recommendation: an outer script or skill that runs a separate judge (`claude -p`, own folder), passes the fault list back and keeps the best version, with a Stop hook or `/goal` only for executable conditions.
