# Banking Policy and Compliance Assistant (RAG): Python model service

FastAPI service that owns model training and inference. The Java service calls it over HTTP.
See the [tutorial](../docs/tutorial/03-python-model-service.md).

```bash
uv sync
uv run pytest
ML_ENVIRONMENT=dev uv run uvicorn compliancerag.main:app --reload
```
