# ADR 0002: Hexagonal architecture enforced by tests

**Status:** Accepted

## Context

AI systems change fast: models, vector stores and LLM providers are replaced often.
Business rules and audit requirements change slowly.

## Decision

Use ports and adapters. The domain and application layers are plain Java and plain Python
with no framework imports. Models, HTTP, storage and providers are adapters. ArchUnit tests
fail the Java build when the rule is broken.

## Consequences

- Swapping a model or provider means adding an adapter, not editing use cases.
- Use cases are unit-tested without Spring or FastAPI.
- A little more code (DTO and domain mapping), accepted for long-term changeability.
