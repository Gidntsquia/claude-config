# RAG basics and how people use it
Answers: what RAG is; how retrieval pipelines work; BM25 against vectors and rerankers; how RAG fails and is measured; when not to use it

Researched 2026-12-09 14:03–14:04 ET by the researcher subagent. Every line carries its source URL.

## Definition

- Original paper: "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", Lewis, Perez, Piktus, Petroni, Karpukhin, Goyal, Küttler, Lewis, Yih, Rocktäschel, Riedel, Kiela, NeurIPS 2020. RAG models are "models which combine pre-trained parametric and non-parametric memory for language generation." — https://arxiv.org/abs/2005.11401

## Pipeline

- Stages: ingestion, chunking, embedding, loading into a vector database, retrieval (semantic, keyword or hybrid), reranking, augmentation (results plus the query go into the prompt), generation. — https://www.pinecone.io/learn/retrieval-augmented-generation/

## Retrieval methods

- Dense embeddings (DPR, 2020): beat Lucene-BM25 by 9–19% absolute in top-20 passage accuracy. — https://arxiv.org/abs/2004.04906
- BM25 / keyword: exact matching of words and identifiers that embeddings can miss. — https://www.anthropic.com/news/contextual-retrieval
- Hybrid: semantic plus keyword results merged, then reranked. — https://www.pinecone.io/learn/retrieval-augmented-generation/
- Reranking: scores about 150 candidates and passes only the top 20 to the model. — https://www.anthropic.com/news/contextual-retrieval
- Contextual retrieval (Anthropic): Claude writes a short context note added to each chunk before embedding and BM25 indexing. Top-20 retrieval failures fell 35% with contextual embeddings, 49% with contextual BM25 added, 67% with reranking on top (5.7% down to 1.9%). — https://www.anthropic.com/news/contextual-retrieval
- GraphRAG (Microsoft): adds a knowledge graph, a hierarchy of communities and community summaries; connects scattered facts and answers questions about a whole collection, where plain vector RAG falls short. — https://microsoft.github.io/graphrag/
- Agentic RAG: agents plan, reflect and use tools so retrieval runs over several steps instead of one retrieve-then-generate pass (survey, Singh et al., 2025). — https://arxiv.org/abs/2501.09136

## Failure modes

- Barnett et al., 2024, "Seven Failure Points When Engineering a Retrieval Augmented Generation System": missing content, missed the top-ranked documents, not in context, not extracted, wrong format, incorrect specificity, incomplete. — https://arxiv.org/html/2401.05856v1
- Lost chunk context: chunking strips out which company or time period a passage is about. — https://www.anthropic.com/news/contextual-retrieval
- Stale index: the index drifts out of sync with the files. — https://www.latent.space/p/claude-code

## Measuring quality

- RAGAS metrics: Context Precision, Context Recall, Context Entities Recall, Noise Sensitivity, Response Relevancy, Faithfulness (0–1: how well the answer's claims are backed by the retrieved context). — https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/ and https://docs.ragas.io/en/stable/concepts/metrics/available_metrics/faithfulness/
- Anthropic measures retrieval by top-20 retrieval failure rate (1 minus recall@20). — https://www.anthropic.com/news/contextual-retrieval

## How people use RAG

- Support: LinkedIn's support team used knowledge-graph RAG over past tickets and cut median resolution time by 28.6% (case dated 2024). — https://www.zenml.io/llmops-database/knowledge-graph-enhanced-rag-for-customer-service-question-answering
- Code search: Cursor embeds code chunks for semantic search (post dated January 2026). — https://cursor.com/blog/secure-codebase-indexing
- Agent memory: MemGPT pages memory in and out of the context for agents. — https://arxiv.org/abs/2310.08560
- Enterprise and docs Q&A: listed among the top uses for 2026. — https://www.glean.com/perspectives/top-10-enterprise-use-cases-for-rag-models-in-2026

## When not to use RAG

- Anthropic's cut-over: a knowledge base under about 200,000 tokens (about 500 pages) goes whole into the prompt, no RAG; prompt caching makes that more than 2x faster and up to 90% cheaper. — https://www.anthropic.com/news/contextual-retrieval
- Claude Code: Boris Cherny on Latent Space, 2025-05-07: "very, very early versions of Claude actually used RAG"; the team "landed on just agentic search" (grep, glob, reading files) because the index went out of sync and raised security concerns; the cost is more latency and tokens. — https://www.latent.space/p/claude-code

## Not checked: left out of the report

- DoorDash Dasher support (page not opened); Sourcegraph Cody embeddings (vendor-side blog); Aquant; the "RAG + a local vector db ... agentic search generally works better" line (no primary source found).
