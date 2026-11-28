# 1. Setup

## Prerequisites

| Tool | Version | Why |
| --- | --- | --- |
| Java (Temurin) | 21 LTS | Enterprise service |
| Python | 3.12+ | Model service |
| [uv](https://docs.astral.sh/uv/) | latest | Python packaging and virtual environments |
| Docker + Docker Compose | recent | Run the full stack locally |
| Git | any | Version control |

## Get the code

```bash
git clone https://github.com/SaadShafi/enterprise-ai-compliance-rag.git
cd enterprise-ai-compliance-rag
cp .env.example .env   # then edit the values; never commit .env
```

## Run the tests

```bash
cd python && uv sync && uv run pytest && cd ..
cd java && ./gradlew test && cd ..
```

Both suites must be green before you change anything. That way, any later failure is
caused by your change.

## Run the full stack

```bash
docker compose up --build
```

| Service | URL |
| --- | --- |
| Java API | http://localhost:8080 |
| Python model service | http://localhost:8000/health |
| Keycloak (identity provider) | http://localhost:8180 |

Next: [architecture walkthrough](02-architecture.md).
