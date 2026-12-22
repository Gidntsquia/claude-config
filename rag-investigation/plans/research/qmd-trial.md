# qmd trial: install, commands, machine, test cases
Answers: how to install and run qmd search; where qmd keeps its index and models; qmd speed and known issues on WSL2; cross-project repeat cases

Researched 2026-12-09 4:09 PM ET by the researcher subagent, read-only. Nothing was installed.

## Install

- qmd v2.9.0, MIT. `npm install -g @tobilu/qmd`, `bun install -g @tobilu/qmd`, or with no install `npx @tobilu/qmd`. Needs Node >= 22 or Bun >= 1.0.0. Depends on node-llama-cpp 3.22.3, sqlite-vec 0.1.9, better-sqlite3 13.2.0. — https://raw.githubusercontent.com/tobi/qmd/main/package.json , https://github.com/tobi/qmd

## Models

- embeddinggemma-300M-Q8_0 (embedding, about 300 MB), qwen3-reranker-0.6b-q8_0 (rerank, about 640 MB), qmd-query-expansion-1.7B-q4_k_m (query expansion, about 1.1 GB). Downloaded from HuggingFace on first use into `~/.cache/qmd/models/`. `QMD_EMBED_MODEL` swaps the embedding model. — https://github.com/tobi/qmd

## Commands

- `qmd collection add <dir> --name <n> --mask "**/*.md"` (a comma-separated mask is a union); `qmd embed` (`-f` forces a full re-embed); `qmd update`.
- Search modes: `qmd search` (BM25 keyword, loads no model), `qmd vsearch` (vector), `qmd query` (hybrid with query expansion and rerank).
- `-n <num>` result count (default 5; 20 with `--json` or `--files`). Output: `--json`, `--files`, `--format json|files`; also `--all`, `--min-score`.
- MCP: `qmd mcp` over stdio (`qmd mcp --http` on localhost:8181); tools query, get, multi_get, status, metadata.
- — https://github.com/tobi/qmd

## Index location

- Index `~/.cache/qmd/index.sqlite`; config `~/.config/qmd/index.yml`. `XDG_CACHE_HOME` moves the index and the models; `XDG_CONFIG_HOME` or `QMD_CONFIG_DIR` moves the config. `--index <name>` picks a named index (file location not documented). `qmd init` makes a project-local `.qmd/`. — https://github.com/tobi/qmd
- Always skipped: node_modules, .git, .cache, vendor, dist, build. Other dot folders: not stated.
- Not documented: whether one collection rooted at the projects root with mask `**/plans/**/*.md` works. It is an inference from the glob-mask feature.

## This machine

- node v24.20.0, bun 1.4.2, npm/npx 11.19.0, all under `~/.nvm`. 660 GB free on /. 4 CPUs, 11 GB RAM (6 GB available). `nvidia-smi -L` lists an RTX 3080. — probes run 4:08 PM ET
- GPU: the README does not mention WSL. Issue #640: CUDA on WSL2 works only after node-llama-cpp is compiled against the CUDA toolkit inside WSL, after fixing old cuBLAS 10.2 stub libraries. `QMD_LLAMA_GPU=auto|cuda|vulkan|false`, `QMD_FORCE_CPU`, `--no-gpu` choose the backend. — https://github.com/tobi/qmd/issues/640

## Speed

- No published throughput or latency figures for CPU. Issue #1112 (i5-8300H): query expansion 3–8 s per query, some 25–36 s. Issue #952 (Apple M5): vsearch about 70 s on 11k vectors. Idle model contexts reload after 5 minutes, about 1 s. — https://github.com/tobi/qmd/issues/1112 , https://github.com/tobi/qmd/issues/952

## Known problems

- Open issues: #640 (CUDA build on WSL2), #957 (a failed embedding context does not fall back to CPU), #942 (each concurrent qmd run loads its own models; RAM), #977 (vsearch/query hang silently when model files are missing or corrupt), #935 (embed fails mid-run with DisposedError, exit 0), #1039 (a vsearch killed by timeout leaves a 100%-CPU orphan), #938 (MCP SIGSEGV on vector queries), #707 (`bun not found` after npm install), #1151 (2.9.0 orphan-vector cleanup picks the wrong index). — https://api.github.com/search/issues?q=repo:tobi/qmd+is:issue+state:open

## Test cases

- Case 1, the user's words: /home/jaxon/files/worker-building/plans/archive/PLAN-2026-11-18-finishable-c16-test-one-new-worker-text.md:13: "Variant: "Worker decides. Review agent definition research in the assistant-agent project for best practices"". Earlier file: /home/jaxon/files/evaluator-building/plans/research/agent-design.md (2026-11-15), which never says "definition".
- Case 2, Deadlock API. The helper's and the finder's files are dated 2026-12-05; the mod's files are dated 12-08/12-09, so the mod is the later project. Earlier files: /home/jaxon/files/deadlock-street-brawl-helper/plans/research/patch-and-api.md (line 15, the hero-stats route) and /home/jaxon/files/deadlock-optimal-build-finder/plans/research/patch-11-30-refresh.md (line 9, `/v1/patches`). The mod's later lines: deadlock-street-brawl-mod/plans/research/build-prediction.md:5 "Ordered picks: `GET https://api.deadlock-api.com/v1/matches/metadata?include_player_items=true`"; drafts-yardstick.md:7 and :27. The user's own Ask words for the mod's API question were not read.
- Case 3 (weak): /home/jaxon/files/deadlock-street-brawl-mod/plans/archive/PLAN-2026-12-08-street-brawl-helper-0-5.md:11: "My game tends to lag when I have the mod installed. Investigate if there is any way to optimize our mod…". Earlier file: /home/jaxon/files/deadlock-street-brawl-helper/plans/research/mod-0-4.md (2026-12-07; line 24 is the 50 ms draw tick).
- No further cross-project repeat was found with confidence. The auto-mode-denial notes were set aside: they are worker notes, not Ask lines.
