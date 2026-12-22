# Pick quality and how others give an agent a memory of past research
Answers: why a model's file pick ranked the right file low; how to improve LLM list ranking; shuffled orders, notes, agent memory of past research

Researched 2026-12-10, about 8:29 to 8:45 PM ET (one clock reading, at 8:29 PM), by a researcher subagent, read-only. No pick was run.

## Why cases 1 and 3 landed at rank 4

Catalog lines from `trial/raw/catalog/catalogs-at-picks/research-sections.tsv` (tab shown as →), picks from `trial/catalog-results.md` "Paths picked", configuration research, sections, Sonnet.

Case 1, picked in order: `assistant-agent/plans/research/I-online-2026-11-17.md`; `assistant-agent/plans/research/A-anthropic-docs.md`; `worker-building/plans/research/agent-definition-practices.md`; `evaluator-building/plans/research/agent-design.md` (expected); `assistant-agent/plans/research/J-helper-system.md`.

- expected: `evaluator-building/plans/research/agent-design.md→Agent-design research: where it is and what it says for this fix→Where it is | Rules | What they mean for this fix`
- rank 1: `assistant-agent/plans/research/I-online-2026-11-17.md→I: online research, Nov 17 (adds to A-anthropic-docs.md)→Agent files | Session behaviour | Session state from outside | Guidance for a strict agent`
- rank 2: `assistant-agent/plans/research/A-anthropic-docs.md→The list below has 28 rules and the 19 frontmatter fields. Quotes from the promp→` (no sections)
- rank 3: `worker-building/plans/research/agent-definition-practices.md→Agent-definition practices from the assistant-agent project (researcher, 2026-11-16 11:58 PM ET)→Practices | What it says hurts | Form of a fix for the diagnosed stop`
- The query names "the assistant-agent project" and "agent definition"; ranks 1 and 2 sit under `assistant-agent/`, rank 3's heading holds both phrases, the expected line holds neither. Rank 3 is arguably a right answer too.

Case 3, picked in order: `deadlock-street-brawl-mod/plans/research/code-findings.md`; `deadlock-street-brawl-mod/plans/research/fitted-scorer.md`; `deadlock-street-brawl-helper/plans/research/advice-mod.md`; `deadlock-street-brawl-helper/plans/research/mod-0-4.md` (expected); `deadlock-street-brawl-helper/plans/research/probe2.md`.

- `code-findings.md` has a section named "Lag"; the expected line has no lag or performance word (its 50 ms draw tick is only in the body).
- `fitted-scorer.md` is dated 2026-12-10, two days after the case's plan of 2026-12-08: the catalog offered a file that did not exist when the question was asked.

Haiku's top 3 matched Sonnet's in both cases; it put a different file at rank 4.

## The pick prompt

`trial/catalog.py` lines 45–51 and 197–200: `<catalog>\n{catalog}</catalog>\n\n{INSTRUCTION[kind]} {ASK}\n\nRequest: {query}\n`. INSTRUCTION["sections"]: "Each line above is one file from past projects' plans/ folders: its path, a tab, its first heading, a tab, and its section names." ASK: "Pick the {n} files most likely to hold earlier work that helps with the request below. Answer with exactly {n} paths copied from the catalog, one per line, best first, and nothing else." with n=5. The outputs held exactly 5 paths.

## What the catalog holds

- 218 of the 353 lines have the heading "user": all are `assistant-agent/plans/research/replay-after-1107/*/turnN.md` replay transcripts.
- 55 more lines are copies under `agent-eval-experiment/runs/.../repo/plans/research/`.
- About 80 lines are real research files (353 − 218 − 55, if the two groups do not overlap; not checked).

## More test cases

- No `PLAN.md` or `archive/PLAN-*.md` under `/home/jaxon/files/*/plans/` cites another project's `plans/research/` path.
- Two weak candidates, both pointing at the claude-config wiki, not at a research file: `godot-test/plans/archive/PLAN-2026-10-25-why-claude-bypasses-godot-ai-adherence-rerun.md` line 10; `assistant-agent/plans/archive/PLAN-2026-11-05-assistant-partner-rewrite.md` line 4.
- The 12 past planner sessions where the user asked for research (see `plans/research/planner-wiring.md` "Past planner sessions") are a second source of real asks.

## Published findings

- RankZephyr matches RankGPT-4 with a sliding window of 20, stride 10, over the top 100 (https://arxiv.org/abs/2312.02724); RankLLM's default is the same window in one pass (https://arxiv.org/pdf/2505.19284).
- Zero-shot full-list ranking is faster but less effective than sliding windows; fine-tuned, it beats them (https://arxiv.org/abs/2412.14574).
- Chroma "Context Rot": 18 models, accuracy falls with input length and with each distractor; focused input (about 300 tokens) beat full (about 113k) for every model (https://www.trychroma.com/research/context-rot). No figure at 30k–50k tokens in the text.
- LlamaIndex Document Summary Index: one summary per document, a model picks documents from batches of summaries; no accuracy number (https://www.llamaindex.ai/blog/a-new-document-summary-index-for-llm-powered-qa-systems-9a32ece2f9ec).
- Permutation self-consistency: rank several shuffles of the list and merge (Kemeny, Borda, RRF), up to 7–18% better for GPT-3.5 (https://arxiv.org/abs/2310.07712).
- Anthropic, context engineering: keep "lightweight identifiers (file paths, stored queries, web links)" and load just in time; subagents return 1,000–2,000-token summaries (https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents).
- Anthropic, multi-agent research: subagents write to files and pass back references (https://www.anthropic.com/engineering/multi-agent-research-system).
- Memory tool plus context editing: +39% on an internal agentic-search eval (https://claude.com/blog/context-management).
- Cline Memory Bank: fixed short files read at task start; no measured result (https://docs.cline.bot/prompting/cline-memory-bank).
- A-MEM: a note (context, keywords, tags) written when a memory is stored, linked to older ones (https://arxiv.org/abs/2502.12110).
- No Anthropic page read gives model-choice guidance for a ranking step.

## Ways to raise the rank, by gain against cost

1. Clean the catalog: leave out the 218 replay transcripts and the 55 run copies (about 80 lines remain). Free, measurable on the saved catalogs. May not reorder cases 1 and 3 on its own.
2. Ask for 10 picks. Free; very likely brings both rank-4 files in; moves the work to the reading step.
3. Merge 2–3 picks over shuffled catalog orders (Borda or RRF). 2–3 times the pick's cost.
4. Richer lines: project name and date are free; a one-line note needs a model pass or a line written when the research file is saved. Only a note would surface case 3's "lag".
5. A reason before the answer: no evidence found.
6. A stronger picker: untested, most expensive.

The researcher recommends 1, then 10 picks over 2–3 shuffled orders.

## What to do with the picked paths

The published designs pass identifiers, not contents. The researcher recommends handing the paths to the researcher as "read these first"; if the planner reads anything itself, headings and sections only.

## Closest published pattern

Claude Code's MEMORY.md index plus topic files, and LlamaIndex DSI in mechanism. What they add that this trial lacks: a note written when the memory is stored; pruning; links between notes; recency weighting. The researcher recommends a one-line note written when each research file is saved.

## Not checked

- Top-5 against top-10 or top-20 recall; reason-first evidence; Generative Agents, MemGPT/Letta, Cursor and Windsurf rules; Chroma's chart values at 30k–50k; whether the 55 run copies overlap the 218 replay lines.
