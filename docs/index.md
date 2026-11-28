# Banking Policy and Compliance Assistant (RAG)

**Project 12 of 16 in [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab)** - RAG - lead language: **Java**

Permission-aware RAG over banking regulations and internal policies, with citations, hybrid search, re-ranking and RAGAS evaluation.

## What you will build

**Java**

- Spring AI RAG service: retrieval, re-ranking, cited answers
- Document-level access control and audit of every Q&A

**Python**

- Ingestion: parsing, semantic chunking, metadata
- RAGAS evaluation with a golden test set

## Architecture at a glance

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

Start with the [tutorial](tutorial/01-setup.md).
