# Local, free retrieval tools
Answers: which free local search or embedding tools fit a few thousand markdown files; how coding agents keep memory across sessions; MCP retrieval servers

Researched 2026-12-09 14:03 ET by the researcher subagent.

## On this machine

- Installed: `sqlite3` (/usr/bin/sqlite3), `uv` (~/.local/bin/uv), `python3` (/usr/bin/python3); Python's sqlite is 3.46.1. Not on PATH: `ollama`, `rg`. — `command -v ollama rg sqlite3 uv python3`

## Embeddings on CPU

- sentence-transformers 6.3.0 (Apache-2.0); small model all-MiniLM-L6-v2, 90.9 MB, Apache-2.0. — https://pypi.org/project/sentence-transformers/ , https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- Ollama v0.40.21; nomic-embed-text, 274 MB, Apache-2.0. — https://github.com/ollama/ollama/releases , https://ollama.com/library/nomic-embed-text
- fastembed 0.9.1 (Apache-2.0), ONNX on CPU. — https://pypi.org/project/fastembed/

## Stores that need no server

- sqlite-vec 0.1.9 (MIT/Apache-2.0) — https://pypi.org/project/sqlite-vec/
- lancedb 0.42.1 (Apache-2.0) — https://github.com/lancedb/lancedb
- chromadb 1.5.9 (Apache-2.0) — https://github.com/chroma-core/chroma
- faiss-cpu 1.16.1 (MIT) — https://pypi.org/project/faiss-cpu/
- Keyword only: SQLite FTS5, built into sqlite — https://www.sqlite.org/fts5.html ; bm25s 0.3.17 (MIT) — https://github.com/xhluca/bm25s ; rank-bm25 0.2.2 (Apache-2.0) — https://pypi.org/project/rank-bm25/ ; ripgrep — https://github.com/BurntSushi/ripgrep

## Ready-made MCP servers

- tobi/qmd (MIT): BM25, vector search and LLM rerank, all local through node-llama-cpp with GGUF models, no paid API, own index-update command. — https://github.com/tobi/qmd
- shinpr/mcp-local-rag (MIT): local semantic plus keyword search. — https://github.com/shinpr/mcp-local-rag
- basic-memory (AGPL-3.0): local markdown notes, indexed. — https://github.com/basicmachines-co/basic-memory
- Official "memory" knowledge-graph server: local JSON file, no API. — https://github.com/modelcontextprotocol/servers

## What Claude Code already has

- CLAUDE.md and auto memory (MEMORY.md, first 200 lines or 25 KB loaded, scoped per repository). — https://code.claude.com/docs/en/memory
- Skills and subagents. — https://code.claude.com/docs/en/features-overview.md , https://code.claude.com/docs/en/agents.md
- MCP tool search (deferred tools, on by default). — https://code.claude.com/docs/en/mcp.md
- No built-in semantic or vector search was found in these docs; search is the agent's own Grep/Glob.

## A. Which approach fits a few hundred to a few thousand markdown files

The researcher's judgement, not a benchmark. Method order by how well each finds a file whose wording differs from the query: hybrid, then keyword index, then grep, then a curated file.

1. Agent runs grep: no setup, no upkeep; the baseline.
2. SQLite FTS5 or bm25s keyword index: about an hour of scripting; rebuilt by a hook or cron in seconds; ranked keyword hits beat raw grep a little.
3. Embeddings (MiniLM or nomic) plus sqlite-vec: 100–300 MB of models and an incremental re-embed step; helps only when the wording differs from the query.
4. Hybrid through qmd as an MCP server: one install, its own index-update command; best recall.

Recommended by the researcher: grep plus a curated file first, then qmd if misses show up. — https://github.com/tobi/qmd , https://www.sqlite.org/fts5.html , https://github.com/asg017/sqlite-vec

## B. How people give coding agents memory across sessions

- Plain files: Claude Code CLAUDE.md and auto memory — https://code.claude.com/docs/en/memory ; basic-memory — https://github.com/basicmachines-co/basic-memory ; memory-bank-mcp serves memory-bank files over MCP — https://github.com/alioshr/memory-bank-mcp
- Reflexion (MIT, NeurIPS 2023): stores verbal self-reflections on failures as plain text in a buffer, no embeddings. — https://github.com/noahshinn/reflexion
- claude-mem (Apache-2.0): captures sessions with hooks, compresses them with a model and re-injects them. — https://github.com/thedotmack/claude-mem

## Not checked: left out of the report

- fastembed's default model size; ripgrep's licence; zilliztech/claude-context's defaults; the Cline Memory Bank URL; whether claude-mem uses vector search.
