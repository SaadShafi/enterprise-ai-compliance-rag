# 5. Security

Security is a prerequisite, not a phase. The full analysis is in the
[threat model](../security/threat-model.md).

## Controls already in the starter code

| Control | Where |
| --- | --- |
| OAuth2 / OIDC JWT authentication, scope `ai.analyze`, deny by default | `SecurityConfig.java` |
| Stateless API, CSP and frame-deny headers | `SecurityConfig.java` |
| Input validation at the edge and invariants in the domain | Controller DTOs, domain records, Pydantic schemas |
| Service-to-service token with constant-time comparison | `python/.../api/app.py` |
| Refuse to start without secrets outside dev | `Settings.validate_for_runtime` |
| Request body size limits | Python middleware, Tomcat settings |
| No stack traces or internal messages in errors | `application.yml`, `ApiExceptionHandler` |
| Masked identifiers in audit logs | `LoggingAuditAdapter` |
| Fail-safe on model outage | `PythonModelClient.failSafe` |
| Non-root, minimal container images | `java/Dockerfile` (distroless), `python/Dockerfile` |
| Static analysis, dependency and secret scanning | CodeQL, Dependabot, dependency review, pip-audit, GitHub secret scanning |

## Project-specific focus

- Permission-aware retrieval
- Prompt injection hidden inside documents
- Citations required for every answer

## Set up Keycloak locally

1. Open http://localhost:8180 and sign in with the admin credentials from your `.env`.
2. Create realm `enterprise-ai`.
3. Create client scope `ai.analyze` (include in token scope: on).
4. Create a confidential client `demo-client` with service accounts enabled, and add `ai.analyze` as a default scope.
5. Put the client secret in your `.env` as `DEMO_CLIENT_SECRET`, never in code.

Next: [run, deploy and extend](06-deploy-and-extend.md).
