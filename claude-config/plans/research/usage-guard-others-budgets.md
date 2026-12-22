# What other agent tools do about budgets and caps
Answers: how Claude Code, Codex, Cursor, Copilot, Devin, Amp, Factory, Roo, Aider, OpenHands, Docker Agent keep coding agents under budget, what they do at the cap, what works, which fit a local Claude Code hook.

Researched 2026-12-20, 4:20 PM ET, tier `external`.

## Claude Code
- `--max-budget-usd` / `--max-turns`: print mode only; checked against Claude Code's own estimate incl. subagents; can overshoot by one response (code.claude.com/docs/en/cli-reference).
- At its limit a headless/SDK run ends `error_max_turns`/`error_max_budget_usd` with no final text; further subagents fail `Budget limit reached` (v2.1.217+). The model is not told the limit (code.claude.com/docs/en/agent-sdk/agent-loop).
- At a claude.ai usage limit an interactive session waits and continues by itself after the reset, on by default (v2.1.234+), off with `autoContinueAtUsageLimit: false` (code.claude.com/docs/en/interactive-mode#wait-for-a-usage-limit-to-reset): Claude Code's own example of waiting out a cap.
- Costs page advice: plan mode first, Sonnet/Haiku subagents, lower effort, hooks that trim output (last 100 lines of test output), "Test incrementally"; agent teams use about 7× tokens (code.claude.com/docs/en/costs).

## Others
- Codex: users see "You've reached your usage limit ... try again after <time>"; no documented in-run cap (forum only; unverified).
- Cursor agent: stops after 25 tool calls, user must ask to continue; users found "Resume" unreliable (forum.cursor.com/t/.../62836).
- GitHub Copilot coding agent: 1 premium request per session whatever it does; hard 59-minute session limit; budgets "stop usage when budget is reached" (github.blog changelog 2025-07-10).
- Devin: session limit caps ACUs per user message; at the limit it sleeps until a person wakes it; Cognition says the limit stops it "getting stuck repeating the same actions" and warns waking it often hurts (knowledge.cognition.ai; docs.devin.ai/admin/billing/acu-limits).
- Sourcegraph Amp: user picks a cheaper mode up front; rush mode "67% cheaper and 50% faster", a small task 77% cheaper, but on complex tasks "not much cheaper, if it even arrives at a solution"; later deprecated (ampcode.com/news/rush-mode, rush-2.0).
- Factory Droid: `droid exec --use-spec` plans before acting, planning model set separately; rolling 5 h / 7 d / 30 d limits, then a free open-weight pool; `/limits` sets overage behaviour (docs.factory.ai).
- Roo Code: "Max Requests" (v3.18) and "Max Cost" (v3.25); at either, auto-approval pauses and the user gets "Reset and Continue" (docs.roocode.com/advanced-usage/rate-limits-costs). Cline CLI: only `--retries`, `--timeout`.
- Aider: no enforced budget; reports cost; cheaper `--weak-model` for commits; architect/editor mode; R1+Sonnet record at 14× less cost than o1 (aider.chat).
- OpenHands: V0 `max_budget_per_task`, `max_iterations` 100; V1 removed the per-task budget, UI runs default 500 iterations "nothing bounds them" (issue #17691).

## Studies and designs
- Ramp Labs, "coding agents ignore spend" (2026-04-21, labs.ramp.com/research/coding-agents-ignore-spend/): GPT-5.4 in mini-swe-agent, 50k-token budget. A live budget counter in the prompt was never mentioned in 14,000+ messages and changed neither success nor spend; a tool to request more budget was called 0 times in 5,000+ turns; asked to approve or deny more spend the agent approved 97% (79% worded neutrally); outside controller models judging from the workspace were right 49-67%, 100% with a known success probability. Conclusion: keep spend decisions outside the agent that spends.
- OpenHands proposal #2406 (2026-03-13): at the step limit runs ended as a plain ERROR, work lost, model "never informed"; proposed telling the model its budget, warnings at 80% and 95%, a final best-effort message, a distinct status; closed "not planned" 2026-05-29.
- Docker Agent budgets (docs.docker.com/ai/docker-agent/configuration/budget/): `max_cost`, `max_tokens`, `max_time` per run or shared pots; TUI turns amber then red before the cap; reaching it is final: `budget_exceeded` event, a message naming the limit, no prompt to continue.
- OpenAI Cookbook per-run spending controller: reserves worst-case cost before each call, raises `BudgetExceeded` if over what is left, settles after; model not told; app enforces.
- BATS (earlier file usage-guard-outside-practice.md) found an in-context budget helped web-search agents; Ramp found it ignored by a coding agent.

## What tools do at the cap
Stop and report (Claude Code headless, Docker final, OpenHands plain ERROR); pause until a person continues (Cursor 25 calls, Roo "Reset and Continue", Devin sleep); wait for the reset (Claude Code auto-continue, Codex "try again after"); fall back to a cheaper mode (Factory Droid Core). Users disliked pausing to ask (Cursor threads, Devin's warning).

## Spending less before the cap, as shipped
(a) cheaper mode/model picked up front (Amp, Aider architect/editor, cheaper subagents in Copilot and Claude Code); (b) plan before spending (Factory `--use-spec`, Claude Code plan mode); (c) flat price per session the agent cannot change (Copilot); (d) hooks that trim tool output (Claude Code docs).

## Closest to a local hook over Claude Code workers (researcher's view)
(1) Claude Code's own `--max-budget-usd`/`--max-turns` and subagent `Budget limit reached`; (2) Ramp's outside controller, which our hook already is; (3) Roo's Max Requests with a human reset, like `guard allow`. Also: Docker's final stop naming the limit, OpenHands' 80%/95% warnings plus a final turn, and `autoContinueAtUsageLimit: false` for workers. Pick: keep the hook as the outside controller, settle cheaper forms and launch counts in a plan before running, warn at 80%/95%, end "stop, report, don't wait".

unverified: no study of agents planning a day's launches; Ramp's study is single SWE-bench runs.
