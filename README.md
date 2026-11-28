# Banking Policy and Compliance Assistant (RAG)

[![Java CI](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/java-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/java-ci.yml) [![Python CI](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/python-ci.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/python-ci.yml) [![CodeQL](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/codeql.yml/badge.svg)](https://github.com/SaadShafi/enterprise-ai-compliance-rag/actions/workflows/codeql.yml) ![License](https://img.shields.io/badge/license-Apache--2.0-blue) ![Java](https://img.shields.io/badge/Java-21-orange) ![Python](https://img.shields.io/badge/Python-3.12-blue)

> **Project 12 of 16** in [**Enterprise AI Lab**](https://github.com/SaadShafi/enterprise-ai-lab): open-source, production-grade AI in Java + Python.
> Category: **RAG** - Lead language: **Java**

Permission-aware RAG over banking regulations and internal policies, with citations, hybrid search, re-ranking and RAGAS evaluation.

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


## Architecture

```mermaid
flowchart LR
    client["Client / upstream system"] -->|HTTPS + OAuth2 JWT| api
    subgraph java["Java 21 - Spring Boot (hexagonal)"]
        api["REST adapter<br/>/api/v1/questions"] --> uc["Use case<br/>ComplianceService"]
        uc --> policy["RiskPolicy<br/>(domain)"]
        uc --> audit["Audit adapter<br/>(masked)"]
        uc --> mlc["ML client adapter<br/>circuit breaker"]
    end
    subgraph py["Python 3.12 - FastAPI (clean architecture)"]
        ep["/v1/predict<br/>service token"] --> svc["PredictionService"] --> strat["ModelStrategy<br/>baseline, then trained model"]
    end
    mlc -->|REST, X-Service-Token| ep
```

| | Java (enterprise) | Python (AI) |
| --- | --- | --- |
| Role | Spring AI RAG service: retrieval, re-ranking, cited answers<br/>Document-level access control and audit of every Q&A | Ingestion: parsing, semantic chunking, metadata<br/>RAGAS evaluation with a golden test set |
| Framework | Spring Boot 3, Java 21 | FastAPI, Python 3.12 |
| Architecture | Hexagonal (ports and adapters), enforced by ArchUnit | Clean architecture |

**Target stack:** Spring AI, PostgreSQL + pgvector, BM25 + vector hybrid search, Cross-encoder re-ranker, Docling / Unstructured, Keycloak

**Design patterns:** Strategy (chunking, retriever), Adapter (vector stores, LLM providers), Chain of Responsibility (rewrite -> retrieve -> re-rank -> generate -> validate), Decorator (semantic cache), Repository

**System design:** Ingestion separated from the query path; hybrid retrieval, re-ranking, a groundedness check and an 'I don't know' fallback; routed through the guardrails gateway.

**Big data:** Not needed for the demo; Spark only for millions of documents.

## Quick start

```bash
git clone https://github.com/SaadShafi/enterprise-ai-compliance-rag.git && cd enterprise-ai-compliance-rag

# Python model service
cd python && uv sync && uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn compliancerag.main:app --reload   # http://localhost:8000/docs

# Java enterprise service (new terminal)
cd java && ./gradlew test bootRun                                  # http://localhost:8080

# Or the whole stack
cp .env.example .env && docker compose up --build
```

## Security

Security is a prerequisite here, not an afterthought:

- OAuth2/OIDC JWT with the `ai.analyze` scope, deny-by-default authorisation
- Validation at every boundary, request size limits, no internal errors leaked
- Service-to-service token (constant-time check); the service refuses to start without secrets outside dev
- Fail-safe circuit breaker: a model outage routes cases to manual review, never auto-approves
- Masked identifiers in the audit trail; non-root, minimal container images
- CodeQL, Dependabot, dependency review and pip-audit on every change

Project focus: Permission-aware retrieval; Prompt injection hidden inside documents; Citations required for every answer.
See the [threat model](docs/security/threat-model.md) and [SECURITY.md](SECURITY.md).

## Tutorial

A step-by-step tutorial lives in [`docs/`](docs/index.md) (MkDocs Material):
[setup](docs/tutorial/01-setup.md) - [architecture](docs/tutorial/02-architecture.md) -
[Python service](docs/tutorial/03-python-model-service.md) - [Java service](docs/tutorial/04-java-service.md) -
[security](docs/tutorial/05-security.md) - [deploy and extend](docs/tutorial/06-deploy-and-extend.md)

```bash
pip install mkdocs-material && mkdocs serve   # http://localhost:8000
```

## Repository layout

```text
java/      Spring Boot service (domain, application, adapter, config)
python/    FastAPI model service (domain, application, adapters)
docs/      Tutorial, system design, ADRs, threat model, model card, roadmap
.github/   CI (Java, Python, CodeQL, docs, dependency review), Dependabot, templates
```

## Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

## License

[Apache License 2.0](LICENSE). Built by [Muhammad Saad Shafi](https://saadshafi.com) as part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab).
