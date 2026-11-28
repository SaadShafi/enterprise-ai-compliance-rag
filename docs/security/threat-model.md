# Threat model: Banking Policy and Compliance Assistant (RAG)

Method: STRIDE per data flow, reviewed at every release. Assets: model decisions, input
data (may contain personal data), model artifacts, credentials and the audit trail.

| Threat (STRIDE) | Example | Mitigation |
| --- | --- | --- |
| Spoofing | Caller forges identity | OAuth2 JWT validated against the issuer; service token between Java and Python |
| Tampering | Modified request or model artifact | TLS in transit; input validation; signed, checksummed model artifacts (roadmap) |
| Repudiation | "I never made that decision" | Audit record per decision with model version and masked subject |
| Information disclosure | Personal data in logs or errors | Masking in logs; no stack traces or internal messages in responses |
| Denial of service | Huge payloads, slow model | Body and feature limits; timeouts; circuit breaker; rate limiting (roadmap) |
| Elevation of privilege | Calling the API without the right scope | Scope-based authorisation, deny by default, ArchUnit-enforced layering |

## Project-specific risks

- Permission-aware retrieval
- Prompt injection hidden inside documents
- Citations required for every answer

## OWASP Top 10 for LLM Applications

| Risk | Mitigation in this project |
| --- | --- |
| LLM01 Prompt injection | Input and retrieved content treated as data; system prompts isolated; guardrail filters (Project 10) |
| LLM02 Sensitive information disclosure | PII redaction before prompts and in logs; least-privilege retrieval |
| LLM03 Supply chain | Pinned model and library versions; model provenance recorded in the model card |
| LLM05 Improper output handling | Structured output validated against schemas before use |
| LLM06 Excessive agency | Tool allow-lists, human approval for side-effecting actions |
| LLM07 System prompt leakage | No secrets in prompts; prompts versioned in the repo |
| LLM08 Vector and embedding weaknesses | Permission-aware retrieval; per-tenant collections |
| LLM09 Misinformation | Citations required; groundedness checks; "I don't know" fallback |
| LLM10 Unbounded consumption | Token budgets, rate limits and timeouts per caller |

## Out of scope for the starter

Network policies, WAF and secret rotation belong to the deployment platform and are
documented in the deploy tutorial.
