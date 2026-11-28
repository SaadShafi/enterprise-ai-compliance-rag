# ADR 0001: Java for the enterprise service, Python for models

**Status:** Accepted

## Context

Banking Policy and Compliance Assistant (RAG) needs both state-of-the-art ML tooling and enterprise-grade integration,
security and operability.

## Decision

Python owns training, evaluation and inference (Ingestion: parsing, semantic chunking, metadata, RAGAS evaluation with a golden test set).
Java owns the public API, security, workflows and integration (Spring AI RAG service: retrieval, re-ranking, cited answers, Document-level access control and audit of every Q&A).
They communicate over a versioned HTTP contract (`POST /v1/predict`) and, where
streaming is needed, Kafka events with a schema registry. Lead language for this project:
**Java**.

## Consequences

- Each side uses its strongest ecosystem; no logic is written twice.
- The contract must be versioned and tested on both sides.
- Two build toolchains in CI (Gradle and uv).
