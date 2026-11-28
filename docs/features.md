# Features and API

## What's implemented

### Python retrieval engine (`rag/`)
- **Ingestion**: Markdown policies are split by heading into sections, then into sentence-aware chunks with overlap. Each chunk keeps its document id, title, section, version and **allowed roles** (from front matter)
- **Hybrid retrieval**: a BM25 (Okapi) implementation plus TF-IDF vector similarity, fused with **Reciprocal Rank Fusion**. The vector side sits behind an `EmbeddingPort`, so a neural embedding model (bge, e5, OpenAI) can replace it without touching the rest
- **Permission-aware retrieval**: documents the caller's roles cannot see are filtered out **before** ranking, so they can never leak into an answer
- **Re-ranking**: a lexical cross-scorer (query-term coverage, phrase and section-title matches) re-orders the fused candidates
- **Prompt-injection hygiene**: instruction-like sentences inside documents ("ignore previous instructions...") are dropped from the context
- **Grounded answers with citations**: an extractive answer from the best supporting sentences, each cited `[doc-id §section]`. When the evidence is too weak it answers "I don't know" instead of guessing. An optional generator port uses any OpenAI-compatible LLM and keeps the same citation contract
- **Evaluation**: a bundled golden set with hit@k, MRR, citation accuracy and a correct-refusal rate

### Bundled corpus (`data/policies/`)
Five synthetic banking policies (KYC, AML monitoring, card disputes, data privacy, remittances), with role restrictions.

### Java enterprise layer
- The caller's **roles come only from the JWT** (`roles` claim) and are mapped to document-access roles, so clients can't widen their own access
- **Answer policy**: an answer without citations is replaced by a safe refusal, and answer length is capped
- **Audit trail**: every question and answer is logged with user, roles, cited documents and timestamp

## API

| Method | Path | Service | Purpose |
| --- | --- | --- | --- |
| POST | `/api/v1/compliance/ask` | Java | Ask a policy question (roles taken from JWT) |
| POST | `/v1/ask` | Python | Retrieve, re-rank and answer with citations for given roles |
| POST | `/v1/retrieve` | Python | Ranked chunks only (debugging and evaluation) |
| GET | `/v1/evaluation` | Python | Retrieval and answer metrics on the golden set |
