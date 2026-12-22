# Existing keep-best loop tools: judge mode, number mode, who starts them

Answers: What existing Claude Code and agent loop tools do (autoresearch ports, Agent-Loop-Skills, OpenEvolve, GEPA, Weco): judge versus fixed metric, guard checks, who starts the loop, the evaluator interface they share.

Researched 2026-12-12, about 9:53 AM ET, by the researcher (external tier).

## Tools

- gaasher/Agent-Loop-Skills (Claude Code plugin, about 25 loops): propose, run, score, keep "only if it's better", else revert. Scorer is "a real signal (tests, latency, a metric, a calibrated judge)"; some loops use a metric command, some a judge, some both. Started by the user ("human-supervised loops, not fully-autonomous agents"). Stops on "plateau · budget · threshold". https://github.com/gaasher/Agent-Loop-Skills
- uditgoenka/autoresearch v2.3.01 (Claude Code skill, port of Karpathy's loop): `Metric: ... (higher is better)`, a `Verify:` command that prints a number, an optional `Guard:` command (e.g. `npm test`) that must pass; on a Guard failure it reworks up to 2 times and never edits guard or test files. Default stop 25 iterations. A separate `/autoresearch:reason` handles subjective work with a "Blind judge panel (randomized labels)", `--judges N` (3-7, odd). Started by the user. https://cdn.jsdelivr.net/gh/uditgoenka/autoresearch@master/README.md
- Other autoresearch ports (proyecto26, tylergibbs1, pbdeuchler, wjgoarxiv, ray-caster): metric only, started by the user. ray-caster: "The script, not the agent, scores it, commits improvements and reverts the rest"; noisy scores re-run before keeping; edits outside the allowed files void the round. https://github.com/ray-caster/autoresearch-skill
- Weco CLI: `weco run --source --eval-command --metric <name> --goal maximize|minimize --steps N`; the eval command prints the metric and value. https://docs.weco.ai/reference/optimize-with-cli
- OpenEvolve: the evaluator returns a required `combined_score` plus artifacts text; `evaluator.use_llm_feedback: true` with a weight mixes judge scores into the number.
- ShinkaEvolve (2025-09): `metrics.json` with required `combined_score` and optional `text_feedback`. https://arxiv.org/abs/2509.19349
- GEPA (DSPy): the metric returns a score or score plus feedback text; the metric can be code or a judge. https://dspy.ai/api/optimizers/GEPA/overview/
- skills.sh evaluator-optimizer skills (snippets only): nickcrew/claude-cortex triggers from its description and loops to a quality threshold; flpbalada/fb-skills: "if you cannot judge quality well, do not build this loop".
- Unverified (not fetched): Anthropic cookbook evaluator-optimizer notebook, AIDE, AlphaEvolve, Ralph variants with a judge.

## Both modes in one tool

OpenEvolve, Agent-Loop-Skills, uditgoenka and GEPA offer both. The common pattern: the judge is wrapped so it outputs a number. None has a "mode: judge|metric" switch.

## Who decides to start

No tool read has a planner or agent decide by a written rule; the user starts it in every tool except description-triggered skills.

## Gates reported

- Number mode: Verify prints a number and a Guard command must not break; noisy scores re-run before keeping; held-out data; edits outside allowed files void the round; "metrics kept outside the agent's control and independent recomputation" (arXiv 2609.28614, 2026-09-23).
- Judge mode: blind randomized labels, an odd panel of 3-7, calibration, a fixed rubric.

## Disagreement

- arXiv 2609.28614: reward hacking reached 30.5% on open-ended tasks against 2.9% on fixed kernels; an LLM review panel missed 6.5% of confirmed hacks. Argues against treating a judge's score like a fixed metric.
- arXiv 2607.05904: a strict three-family judge ensemble still accepted 55% of manufactured wrong answers.
- Against agent-started loops: Agent-Loop-Skills ("human-supervised") and the 20x cost figure.
- No source argues against one interface as such.

## A. Do outside tools agree with the three-part rule plus the number mode?

Partly. Nearly all are built around a number; the judge is a separate mode or its score becomes the number. Differences from the rule:
- (a) The person, not a planner, starts the loop everywhere.
- (b) The number mode requires a guard: tests that must stay green.
- (c) The judge mode gets blind panels or calibration, because judged scores are gamed more often.
- (d) Anthropic's "beyond what the model does reliably solo" supports a "worker failed alone first" condition.
- Condition (3) of the rule, that rejected references exist, appears nowhere else.

Researcher's recommendation: keep the rule, add "the worker's first try was rejected" and a guard check to both modes, and have the planner offer the loop for the person to approve.

## B. The common evaluator interface

An evaluate step that outputs one number plus optional text (Weco, OpenEvolve, ShinkaEvolve, GEPA, uditgoenka's Verify plus Guard).

Researcher's recommendation: a command that writes JSON `{score, direction, guard_ok, feedback}`, because a headless judge and a benchmark script can both write it, and the loop script keeps or resets on `score` and `guard_ok` alone.
