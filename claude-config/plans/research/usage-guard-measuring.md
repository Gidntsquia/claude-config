# Measuring whether a coding-agent cost guardrail works
Answers: how others measure a cost guardrail on coding agents, which metrics and baselines, what to record now so next month's audit can compare, cleanupPeriodDays default, OTel, ccusage, Langfuse, Helicone, LiteLLM budgets.

Researched 2026-12-20, 4:17-4:18 PM ET, tier `external`.

## Claude Code's own records
- `cleanupPeriodDays`: days transcripts and app data are kept; default 30, minimum 1; deleted silently by a sweep after session start (code.claude.com/docs/en/settings-reference#cleanupperioddays). Not set in `~/.claude/settings.json` here, so 30 applies (matches transcripts back only to 11-30). Claude Code 2.1.353; no telemetry variables set.
- OTel (code.claude.com/docs/en/monitoring-usage): `claude_code.token.usage` (type input/output/cacheRead/cacheCreation), `claude_code.cost.usage` (USD), attributes `model`, `query_source`, `effort`, `agent.name`, `skill.name`, `session.id`; enabled by `CLAUDE_CODE_ENABLE_TELEMETRY=1` and `OTEL_METRICS_EXPORTER`. Event `claude_code.api_request` with `cost_usd`. No file exporter: history needs a backend.
- `/usage` reads only local history (code.claude.com/docs/en/costs). Anthropic advises "establish a baseline" with a pilot group; enterprise average about $13 per developer per active day, 90% under $30.

## Cost tools
- ccusage (github.com/ryoppippi/ccusage): daily/weekly/monthly/session/5-hour reports, `--instances`/`--project`, `--breakdown`, `--json`; reads `~/.claude/` so covers only what cleanup left.
- Langfuse: tokens and cost per generation, summed by `sessionId`, `userId`, tags.
- Helicone: gateway; `Helicone-Property-<Name>` headers and `Helicone-Session-Id`; Hobby tier keeps 7 days (third-party).
- LiteLLM proxy: USD `max_budget` + `budget_duration` per key/team/user/tag/model, several windows, `soft_budget` alerts only, over-budget request gets 429; spend-log rows with `request_tags`. Named on the Claude Code costs page as the gateway large enterprises use.

## How others measure a guardrail
- Rakesh Menon, "270 runs" (secondtimeisabug.com/blog/coding-agent-guardrails-270-runs/): Claude Code 2.1.296 with no guard, a rules file, and gates (hooks); 3 models × 7 tasks × 5 runs. Measured first-pass success, defects at done, cost per accepted change counting failed runs. Guards barely moved cost (Opus $0.97/$0.84/$0.82); model choice moved it far more.
- Failproof AI / FIRE (arXiv 2609.26048; befailproof.ai): baseline, timing-matched control, policy; pass rate, cost change (-5.2% to +47.7%), firing rate; false blocks counted by replaying past calls against a draft policy; advises observe mode before enforcing.
- FinOps LLM (finopsllm.com/research/agent-spend-guardrails, vendor, June 2026): cost per completed task, retries/steps per task, budget-hit rate (above 5% too tight, above 20% not tight enough), tool-call and model-tier mix; kill switch at 3× last week's average cost per task.
- AgentGuard (arXiv 2609.16287, search result only): plain vs guarded, 3 runs each; abnormal-execution rate 61.4% lower, cost +2.5%, over-refusal (legitimate work skipped).
- No source reports an "override rate" for cost guards (unverified after an extended search).

## What to record from now on
Options found: raise `cleanupPeriodDays` (docs suggest e.g. 3650) so transcripts stay countable (settings.json is the user's edit); a daily per-project usage JSON (ccusage `daily --instances --json` or the guard's own `usage.json`) with the guard log; or an OTel collector with Prometheus/Loki (colemurray/claude-code-otel, freeCodeCamp guide), which needs Docker running. Researcher's pick: raise `cleanupPeriodDays` and save a daily per-project usage file, because both need nothing new running.
