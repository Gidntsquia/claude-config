# Catalog trial: corpus, sizes, the headless call, and what the research says
Answers: how big a catalog of every plans file is; how to call claude -p headless with no tools; which model should pick from a list

Researched 2026-12-10, 10:52 to 11:00 AM ET, by three researcher subagents, read-only. No prompt was sent to a model.

## Corpus today

- 7,004 non-empty `.md` files under a `plans/` folder beneath `/home/jaxon/files` (6,971 in the qmd trial), 4,162 distinct by sha256 (4,129 then). Walked with the same skips as `trial/run_trial.py` lines 225–236 (the `PRUNE` list, dot folders, empty files). — 10:52 AM ET
- `plans/research/` folders hold 355 files, 350 distinct, 1,844,410 bytes.
- `agent-eval-experiment/` plus nested run copies and replays: 5,504 files, 2,836 distinct. Matched by a heuristic (the `agent-eval-experiment/` prefix, or a path holding `/run/`, `/runs/`, `/replay`, `/copies/` or `/run-N`); not a checked list.
- 92.8% of all files start with a `# ` heading (median 52 characters, 90th percentile 121). Research files: 99.2% (median 6, 90th percentile 78); many research files open with a very short heading, which ones was not checked.
- `trial/run_trial.py`: the three cases are the `CASES` list at lines 32–52; `cmd_grep()` (line 202) takes its files from `indexed_files()` (line 195), which reads the qmd index; `rank_of()` line 139; `cmd_count()` line 230 with `PRUNE` at line 227.

## Catalog sizes

One line per distinct file, "relative path, tab, first heading" (the first line cut to 80 characters when there is no `# ` heading). — inline read-only python, 10:52 AM ET

- All files: 660,027 bytes, about 165,000 tokens at 4 bytes per token.
- Research files only: 39,323 bytes, about 9,800 tokens.
- All files minus the agent-eval and nested group: 207,142 bytes, about 52,000 tokens.
- With each file's `## ` section names added: an estimated 2–3 times these sizes; not measured.
- A model-written line per file: about 4,162 calls and about 9 million input tokens for all files; not run.

## Expected files

First line and `## ` sections of the four expected files, under `/home/jaxon/files/<project>/plans/research/`. — 10:52 AM ET

- `evaluator-building/plans/research/agent-design.md`: "# Agent-design research: where it is and what it says for this fix". Sections: Where it is; Rules; What they mean for this fix.
- `deadlock-street-brawl-helper/plans/research/patch-and-api.md`: "# Patch, API and community findings (researched 2026-12-05, about 17:35 ET)". Sections: Updates since 2026-10-30; Match volume; API (openapi.json); Community.
- `deadlock-optimal-build-finder/plans/research/patch-11-30-refresh.md`: "# Research: 11-30 patch refresh (2026-12-05, about 5:36 PM ET)". Sections: Patches; Game counts; Mikaels; Data windows; Rank fallback and styles; Panel; Details and dates; Delivery and untracked files.
- `deadlock-street-brawl-helper/plans/research/mod-0-4.md`: "# Advice mod 0.4.0 research, 2026-12-07 (13:08 to 13:09 ET)". Sections: Pip failure; Pip mark approaches; Card reveal timing; Imbue items; Imbue API; Imbue choice; Imbue picker; Restart path. No heading mentions lag.

## Headless call

- Claude Code 2.1.341. One-shot: `-p, --print`. Model: `--model <alias|full name>`, aliases `haiku`, `sonnet`, `opus`, `fable`. No tools: `--tools ""`. JSON: `--output-format json`, which gives `result`, `session_id`, usage, `total_cost_usd` and a per-model cost breakdown. — `claude --help`, https://code.claude.com/docs/en/headless , 10:55 AM ET
- `--bare` skips CLAUDE.md discovery, hooks and auto-memory but needs `ANTHROPIC_API_KEY` and does not use the subscription login. `--setting-sources` picks which settings load; `--system-prompt` replaces the default prompt; `--restricted` ignores user, project and local settings files; `--strict-mcp-config` skips MCP servers.
- Unverified: whether the JSON carries `duration_ms` and `duration_api_ms`. The headless page does not list them; the Agent SDK's `SDKResultMessage` type defines both (https://code.claude.com/docs/en/agent-sdk/typescript , 11:00 AM ET). The CLI reference page was not read.
- Neither the caching page nor the headless page says whether `claude -p` calls get prompt-cache hits.

## Models

- haiku = Haiku 5.5, sonnet = Sonnet 5.5, opus = Opus 5.5, fable = Fable 5.2, each with a 1M-token context window; on a 1M model a session compacts near 400K by default. — https://code.claude.com/docs/en/model-config , 10:55 AM ET
- Latency ratings: Haiku 5.5 "Fastest", Sonnet 5.5 "Fast", Opus 5.5 and Fable 5.2 "Moderate". No tokens-per-second or time-to-first-token figure is published. — https://platform.claude.com/docs/en/models/overview , 10:58 AM ET
- List prices per million tokens, input / output: Haiku 5.5 $0.10 / $0.50 up to 100k-token prompts and $0.50 / $2.50 above; Sonnet 5.5 $2 / $10; Opus 5.5 $4 / $20; Fable 5.2 $8 / $40. — https://platform.claude.com/docs/en/about-claude/pricing , 10:58 AM ET
- Input weight of one pick at list prices: 165k tokens: Haiku $0.0825, Sonnet $0.33, Opus $0.66, Fable $1.32; 10k tokens: Haiku $0.001, Sonnet $0.02, Opus $0.04, Fable $0.08. The subscription is not billed per token.
- Prompt caching: a 5-minute write costs 1.25 times the input price, a read 0.1 times on most models (0.05 on Opus 5.5 and Sonnet 5.5); minimum 512 tokens. — https://platform.claude.com/docs/en/build-with-claude/prompt-caching , 10:58 AM ET

## What a catalog line should hold

- Anthropic's Contextual Retrieval has Claude write a 50–100 token note per chunk before indexing; top-20 retrieval failures fell 35% with contextual embeddings, 49% with contextual BM25 added, 67% with reranking (5.7% to 1.9%); the notes cost $1.02 per million document tokens with caching. — https://www.anthropic.com/news/contextual-retrieval , 10:54 AM ET
- RAPTOR builds a tree of model-written summaries and raised the best QuALITY score by 20 points with GPT-4. — https://arxiv.org/abs/2401.18059
- doc2query adds the queries a model predicts a document will get; its abstract gives no numbers. — https://arxiv.org/abs/1904.08375
- Claude Code skills: a description should say what the skill does and when to use it, key use case first; only descriptions load until a skill is used. — https://code.claude.com/docs/en/skills
- MCP tool search matches a query against the start of a tool's description, so the words a search would use go first. — https://code.claude.com/docs/en/mcp.md
- llms.txt entries are `- [name](url)` with an optional `: notes`; MEMORY.md is one line per memory with detail in topic files. — https://llmstxt.org/ , https://code.claude.com/docs/en/memory
- No source read compares heading-only lines with heading-plus-section lines for a model picking documents.
- The researcher's recommendation: compare both free kinds; write model summaries only where both miss.

## Which model picks

- Anthropic's model-selection guide names Haiku 5.5 for "the lowest latency and price ... subagent tasks" and Sonnet 5.5 for "speed and capability". — https://platform.claude.com/docs/en/about-claude/models/choosing-a-model , 10:58 AM ET
- Anthropic's prompting guide: put the long document first and the query last; "Queries at the end can improve response quality by up to 30 percent in tests". — https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices , 10:59 AM ET
- "Lost in the Middle" (Liu et al.): models do best when the relevant text is near the start or end of a long input. — https://arxiv.org/abs/2307.03172
- RankGPT (Sun et al.): instructed GPT-4 rerankers match or beat supervised ones; no figure on list length. — https://arxiv.org/abs/2304.09542
- No source read supports or rules out a 10 s median pick at 165k or at 10k tokens.
- The researcher's recommendation: Haiku and Sonnet compared, catalog first and query last.

## Not checked

- LlamaIndex Document Summary Index (the page returned HTTP 404); Chroma's context-rot study (redirect not followed); RankLLM and long-context listwise reranking papers; the CLI reference page.
