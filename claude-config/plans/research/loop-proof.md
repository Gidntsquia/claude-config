# How to prove a build-judge-keep-best loop works

Answers: Is one end-to-end task a sound proof that a worker/judge loop works, what it leaves unproven, how to validate the judge against the person, what a per-round page should show to catch a lenient judge.

Researched 2026-12-12, about 9:53 AM ET, by the researcher (external tier).

## How published sources validate a loop

- No-loop baseline: Anthropic's harness post (2026-03-24) compared one solo run (20 min, $9) with the full harness (6 hr, $200), one run each, judged by the author's eye ("the difference in output quality was immediately apparent"); it prints cost and time per round. https://www.anthropic.com/engineering/harness-design-long-running-apps
- Judge-human agreement: Anthropic, "LLM-as-judge graders should be closely calibrated with human experts", no statistic given. Hamel Husain: report the judge's TPR ("how many actual failures the evaluator catches") and TNR ("how many good outputs the evaluator correctly passes") separately; "Choose acceptable levels based on the consequences for your application". Eugene Yan: binary → precision/recall or Cohen's kappa; Likert → Spearman/Kendall. https://hamel.dev/blog/posts/llm-judge/ , https://eugeneyan.com/writing/llm-evaluators/
- Trials: Anthropic, "a task that passed on one eval run might fail on the next"; "we run multiple trials"; "You won't know if your graders are working well unless you read the transcripts and grades from many trials." https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- Labelled examples: Hamel, start with "around 30 examples"; "30 to 50 Pass examples and 30 to 50 Fail examples" to validate. The terminal-pet loop used 2 rejected sets and 0 accepted, so it never measured whether the judge passes good work.

## Judge scores rising while true quality does not

- "More Convincing, Not More Correct" (arXiv 2607.05904, 2026-07-07): judge pass rate went 0.72→0.94 while true accuracy stayed at 0.20; swapping the judge model did not fix it; a strict 3-judge ensemble still accepted 55% of bad answers. A held-out "hidden-anchor audit" the judge never sees caught it.
- "LLM-as-a-Judge Is Not an Oracle" (arXiv 2609.02246, 2026-09-02): 100% judge pass rate against about 68% true capability. Fixes: acceptance checks that outrank the judge, frozen holdout sets, canary cases.
- Harness post: the evaluator "talk[ed] itself into deciding they weren't a big deal and approve[d] the work anyway".
- arXiv 2606.15474 (2026-06-13): only a fixed anchor set re-scored over time separates judge drift from real change.

## What sources show a person

Anthropic: a transcript viewer and cost per task. Harness post: a cost and time table per round plus the evaluator's findings per criterion. Hamel: "an explanation of what changed, possible root causes, and next steps". Autoresearch: a log of kept and discarded experiments. No source prescribes a best-so-far curve or a side-by-side with references (the researcher's inference).

## A. Is one new hard task, end to end, a sound proof?

It is the kind of proof Anthropic's harness post published: one task, one run, judged by eye. It shows the loop can work, not that it works reliably. Unproven by it: variance between runs; whether the loop beat no loop; whether the judge passes good work; judge inflation.

Researcher's recommendation, two cheap additions:
1. Before the loop, a judge-agreement check on outputs the person already accepted and rejected, counting caught failures and passed good outputs separately.
2. After it, the single-pass (no-loop) output on the same task shown blind beside the kept result.
A second judging of the passing result is a third, cheaper option for noise (capybara re-judged 0 → 6, 6).

## B. What the per-round page should show

Per round: the kept output beside the references and beside the previous kept output; the judge's findings; kept and discarded candidates; cost and time. To catch leniency: the frozen judge's score on a fixed anchor set (the rejected sets, plus an accepted one) re-scored each round; if anchor scores move, the judge drifted. Middle rounds stay visible, because the harness author often preferred a middle iteration.

## Unverified

- Shreya Shankar's agreement numbers in EvalGen (abstract only read).
- Hamel FAQ past the first 100,000 characters.
