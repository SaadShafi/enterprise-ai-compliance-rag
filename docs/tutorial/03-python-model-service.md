# 3. Python model service

The Python service lives in `python/` and follows clean architecture:

```text
src/compliancerag/
  domain/          models.py (AnalysisRequest, Prediction), ports.py (ModelStrategy)
  application/     service.py (PredictionService)
  adapters/
    strategies/    baseline.py (transparent baseline model)
    api/           app.py (FastAPI), schemas.py (DTOs)
  config.py        settings from ML_* environment variables
```

## Step 1: run it

```bash
cd python
uv sync
ML_ENVIRONMENT=dev uv run uvicorn compliancerag.main:app --reload
curl -s -X POST localhost:8000/v1/predict \
  -H 'Content-Type: application/json' \
  -d '{"subject_id": "abc-123", "features": {"amount": 950}}'
```

## Step 2: understand the baseline

`BaselineStrategy` is a transparent logistic model. Every project starts with a baseline
so the real model has a measured number to beat, and so the plumbing can be tested
end to end before any training happens.

## Step 3: plug in a real model

Create a new class that implements `ModelStrategy` (a `version` property and a
`predict` method), then pass it to `PredictionService` in `adapters/api/app.py`.
Nothing else changes: that is the Strategy pattern at work.

For this project the trained model will use: Spring AI, PostgreSQL + pgvector, BM25 + vector hybrid search, Cross-encoder re-ranker, Docling / Unstructured.
Suggested public data: Public banking regulations and policy documents.

## Step 4: quality gates

```bash
uv run ruff check . && uv run ruff format --check .
uv run mypy          # strict typing
uv run pytest        # fails under 85% coverage
uv run pip-audit     # known-vulnerability scan
```

Next: [the Java enterprise service](04-java-service.md).
