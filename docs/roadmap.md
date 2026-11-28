# Next steps: Banking Policy and Compliance Assistant (RAG)

The core of this project is implemented and tested (see [Features and API](features.md)).
These are the production upgrades planned next:

- [ ] Train on the full public dataset (Public banking regulations and policy documents) and publish metrics in the model card
- [ ] Target architecture at scale: Ingestion separated from the query path; hybrid retrieval, re-ranking, a groundedness check and an 'I don't know' fallback; routed through the guardrails gateway.
- [ ] Observability: OpenTelemetry traces, Grafana dashboards, load-test results
- [ ] Hardening: rate limiting, signed model artifacts, SBOM and signed releases
- [ ] Demo video and a hosted live demo

## Target stack

- Spring AI
- PostgreSQL + pgvector
- BM25 + vector hybrid search
- Cross-encoder re-ranker
- Docling / Unstructured
- Keycloak
