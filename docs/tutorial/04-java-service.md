# 4. Java enterprise service

## Step 1: build and test

```bash
cd java
./gradlew build      # compiles, runs unit, web-slice and architecture tests, coverage report
```

## Step 2: follow a request

1. `ComplianceController` validates the JSON body (`@Valid`, size and pattern limits).
2. It maps the DTO to the domain record `ComplianceRequest`, which enforces its own invariants.
3. `ComplianceService` calls `ModelInferencePort` (implemented by `PythonModelClient`).
4. `RiskPolicy` turns the score into `LOW`, `MEDIUM` or `HIGH`, using thresholds from configuration.
5. `AuditPort` records the decision with a masked identifier.

## Step 3: failure behaviour

If the Python service is slow or down, the Resilience4j circuit breaker opens and
`failSafe` returns a score of 0.5 (`MEDIUM`, meaning manual review). The system **fails safe,
not open**: an outage never auto-approves anything.

## Step 4: call it with a token

```bash
TOKEN=$(curl -s -X POST localhost:8180/realms/enterprise-ai/protocol/openid-connect/token \
  -d grant_type=client_credentials -d client_id=demo-client -d client_secret=$DEMO_CLIENT_SECRET \
  | jq -r .access_token)

curl -s -X POST localhost:8080/api/v1/questions/analyze \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"subjectId": "abc-123", "features": {"amount": 950}}'
```

The token needs the `ai.analyze` scope. Create the realm, client and scope in Keycloak
first (see [Security](05-security.md)).

Next: [security](05-security.md).
