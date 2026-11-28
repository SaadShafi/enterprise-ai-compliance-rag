# 2. Architecture walkthrough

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

## Why two languages?

Python owns what it is best at: ingestion: parsing, semantic chunking, metadata, rAGAS evaluation with a golden test set.
Java owns the enterprise side: spring AI RAG service: retrieval, re-ranking, cited answers, document-level access control and audit of every Q&A.
The boundary is a versioned HTTP contract (`POST /v1/predict`), recorded in
[ADR 0001](../adr/0001-polyglot-java-python.md).

## Hexagonal architecture in the Java service

| Package | Role | May depend on |
| --- | --- | --- |
| `domain.model`, `domain.policy` | Business rules, immutable records | Nothing outside the JDK |
| `domain.port.in` / `domain.port.out` | Interfaces the core offers and needs | Domain only |
| `application` | Use cases (`ComplianceService`) | Domain only |
| `adapter.in.web` | REST controller and DTOs | Application, domain, Spring |
| `adapter.out.ml`, `adapter.out.audit` | Python client, audit trail | Domain, Spring |
| `config` | Composition root and security | Everything |

`ArchitectureTest` (ArchUnit) fails the build if the domain or application layer imports
Spring or an adapter. The rule is enforced, not just documented.

## Design patterns used in this project

- Strategy (chunking, retriever)
- Adapter (vector stores, LLM providers)
- Chain of Responsibility (rewrite -> retrieve -> re-rank -> generate -> validate)
- Decorator (semantic cache)
- Repository

In the starter code you can already see: **Adapter** (`PythonModelClient`), **Strategy**
(`RiskPolicy`, `ModelStrategy`), **Circuit Breaker** (Resilience4j), **Facade** (the use case),
**Dependency Injection** via the composition root, and **DTO** separation at the API edge.

## System design

Ingestion separated from the query path; hybrid retrieval, re-ranking, a groundedness check and an 'I don't know' fallback; routed through the guardrails gateway.

**Big data:** Not needed for the demo; Spark only for millions of documents.

Next: [the Python model service](03-python-model-service.md).
