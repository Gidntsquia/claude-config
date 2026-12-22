# Human judgements in the judged loop

Answers: what Anthropic says about human judgements in an LLM judge, how many labels "a few" is, which ways a person's judgement can enter a build-judge-keep-best loop, what each costs the person.

Researched 2026-12-12, about 11:10 PM ET.

## A. What Anthropic says

- "Demystifying evals for AI agents" (https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents, 2026-01-09): "LLM-as-judge graders should be closely calibrated with human experts." and "Once the system is robust, it's sufficient to use human review only occasionally." Human graders are listed as used to calibrate model-based graders; it recommends periodic human review for calibration.
- "Harness design for long-running apps" (https://www.anthropic.com/engineering/harness-design-long-running-apps, 2026-03-24): "I calibrated the evaluator using few-shot examples with detailed score breakdowns." The author read the evaluator's logs, found where its judgement diverged from his, and updated the prompt, over several rounds.
- The docs page (https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) is weaker: human grading is slow and expensive, "Avoid if possible"; for LLM grading, "Test to ensure reliability first, then scale."
- "Building effective agents" says nothing on calibrating a judge; its one line is that the evaluator-optimizer loop fits when a person's feedback demonstrably improves the result.

## B. How many is "a few"

- Anthropic gives no count for checking a judge. Its only number is for eval tasks: 20-50 simple tasks drawn from real failures.
- Hamel Husain (https://hamel.dev/blog/posts/llm-judge/): start with about 30 examples; 30 to 50 of each label for dev and test sets; under 60 the confidence intervals are too wide. His judge reached 90% agreement with the expert after 3 prompt rewrites.

## C. Five ways a person's judgement can enter

Minute figures are the researcher's estimates; no source gives a time per label.

- (a) Few-shot anchors: 6-10 of the user's own accepted and rejected frames, each with a one-line critique, in the judge's prompt. 10-15 minutes, once.
- (b) Calibration gate: the judge must fail the user's rejected frames and pass an accepted one before its verdict counts. No person-minutes per round; a few extra judge sessions.
- (c) Held-out agreement set: 60-100 labelled examples. Hours; this loop does not produce that many outputs.
- (d) Sign-off: the person looks at the kept best before a pass counts. 2-3 minutes per pass.
- (e) Spot checks: the person reads a sample of verdicts and the judge's prompt is rewritten where they disagree (the harness author's loop; EvalGen, https://arxiv.org/abs/2404.12272, found people's criteria drift as they grade). 5-10 minutes per check.

Recommended by the researcher: (a) + (b) + (d). The failure here is a kept result the user rejects by eye; the loop has about 2 rejected sets and no accepted one, so (c) is out of reach; each rejection can become a new anchor, which is (e) done cheaply; the gate catches a judge that drifts across rounds.

## D. Earlier practices that apply

- `terminal-pet/plans/research/critical-judge.md`, "Ways to make an image judge stricter": the judge must fail the known rejected frames before its verdict counts; yes/no per part against a photo.
- `plans/research/loop-proof.md`, "How published sources validate a loop": re-score a fixed anchor set each round, with an accepted example added.
- `plans/research/converging-loop-outside.md`, "Anthropic: judges and graders": a person signing off as a stop rule.
