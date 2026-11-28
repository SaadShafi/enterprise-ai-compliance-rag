# ADR 0003: Security baseline before features

**Status:** Accepted

## Decision

No feature is merged unless the baseline holds: OAuth2 JWT with deny-by-default
authorisation, validation at every boundary, secrets only from the environment or a vault,
fail-safe behaviour when dependencies fail, masked sensitive data in logs, non-root
containers, and CodeQL, Dependabot, dependency review and pip-audit passing.

## Consequences

- Slightly slower start; much cheaper than retrofitting security later.
- The threat model is a living document, updated with every new capability.
