# 6. Run, deploy and extend

## Deploy

Both services ship as small, non-root container images. Any container platform works
(AWS ECS/EKS, Google Cloud Run/GKE, Azure Container Apps). Required configuration:

| Variable | Service | Notes |
| --- | --- | --- |
| `OIDC_ISSUER_URI` | Java | Your identity provider's issuer URL |
| `ML_SERVICE_URL` | Java | Internal URL of the Python service |
| `ML_SERVICE_TOKEN` | Java and Python | 32+ random characters from a secret manager |
| `ML_ENVIRONMENT` | Python | `prod` in production (enables the token check and hides API docs) |

Keep the Python service on a private network. Only the Java service should be public.

## Extend: this project's roadmap

See the [roadmap](../roadmap.md) for the milestones from this starter to v1.0, including:

- Spring AI
- PostgreSQL + pgvector
- BM25 + vector hybrid search
- Cross-encoder re-ranker
- Docling / Unstructured
- Keycloak

## Contribute

Read [CONTRIBUTING.md](https://github.com/SaadShafi/enterprise-ai-compliance-rag/blob/main/CONTRIBUTING.md), pick an issue, and open a pull request.
