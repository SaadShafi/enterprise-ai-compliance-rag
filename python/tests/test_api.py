import pytest
from fastapi.testclient import TestClient
from pydantic import SecretStr

from compliancerag.adapters.api.app import create_app
from compliancerag.config import Settings

TOKEN = "t" * 40


@pytest.fixture
def client() -> TestClient:
    settings = Settings(environment="test", service_token=SecretStr(TOKEN))
    return TestClient(create_app(settings))


def test_refuses_to_start_without_token_outside_dev() -> None:
    with pytest.raises(ValueError, match="ML_SERVICE_TOKEN"):
        create_app(Settings(environment="prod", service_token=None))


def test_dev_mode_allows_missing_token_and_exposes_docs() -> None:
    dev = TestClient(create_app(Settings(environment="dev")))
    assert dev.post("/v1/predict", json={"subject_id": "a1"}).status_code == 200
    assert dev.get("/docs").status_code == 200


def test_health_is_public_and_sets_security_headers(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["model_version"]
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert client.get("/docs").status_code == 404


def test_predict_requires_service_token(client: TestClient) -> None:
    body = {"subject_id": "a1", "features": {"x": 1.0}}
    assert client.post("/v1/predict", json=body).status_code == 401
    wrong = client.post("/v1/predict", json=body, headers={"X-Service-Token": "wrong"})
    assert wrong.status_code == 401


def test_predict_returns_score(client: TestClient) -> None:
    response = client.post(
        "/v1/predict",
        json={"subject_id": "abc-123", "features": {"amount": 950.0}},
        headers={"X-Service-Token": TOKEN},
    )
    assert response.status_code == 200
    payload = response.json()
    assert 0.0 <= payload["score"] <= 1.0
    assert isinstance(payload["model_version"], str)


@pytest.mark.parametrize(
    "body",
    [
        {"subject_id": "<script>", "features": {}},
        {"subject_id": "a1", "features": {"x": "NaN"}},
        {"subject_id": "a1", "unexpected": True},
        {"subject_id": "a1", "features": {"n" * 65: 1.0}},
    ],
)
def test_predict_rejects_invalid_input(client: TestClient, body: dict[str, object]) -> None:
    response = client.post("/v1/predict", json=body, headers={"X-Service-Token": TOKEN})
    assert response.status_code == 422


def test_rejects_oversized_bodies(client: TestClient) -> None:
    response = client.post(
        "/v1/predict",
        content=b"x" * 70_000,
        headers={"X-Service-Token": TOKEN, "Content-Type": "application/json"},
    )
    assert response.status_code == 413
