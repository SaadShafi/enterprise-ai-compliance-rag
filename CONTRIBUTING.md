# Contributing to Banking Policy and Compliance Assistant (RAG)

Thanks for helping. This project is part of [Enterprise AI Lab](https://github.com/SaadShafi/enterprise-ai-lab), a series of
open-source, production-grade AI projects in Java and Python.

## Workflow

1. Open an issue first for anything larger than a small fix, so we can agree on the approach.
2. Fork the repo and create a branch: `feat/<short-name>` or `fix/<short-name>`.
3. Follow [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`).
4. Make sure all checks pass locally (see below), then open a pull request using the template.
5. Every pull request needs a passing CI run and one approving review.

## Local checks

```bash
# Java service
cd java && ./gradlew build

# Python model service
cd python && uv sync && uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run pytest

# Documentation site
pip install mkdocs-material && mkdocs serve
```

## Standards

- Architecture: hexagonal in Java (enforced by ArchUnit), clean architecture in Python.
  The domain layer never imports a framework.
- Every significant design decision gets an ADR in `docs/adr/`.
- Tests are required for new behaviour. Coverage must not go down.
- No secrets, real customer data or large binaries in the repository.

By contributing you agree that your contributions are licensed under the Apache License 2.0.
