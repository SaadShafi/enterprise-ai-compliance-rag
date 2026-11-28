from compliancerag.adapters.strategies.baseline import BaselineStrategy
from compliancerag.application.service import PredictionService
from compliancerag.domain.models import AnalysisRequest
from compliancerag.domain.ports import ModelStrategy


def test_baseline_implements_port() -> None:
    assert isinstance(BaselineStrategy(), ModelStrategy)


def test_baseline_is_neutral_without_weights() -> None:
    prediction = BaselineStrategy().predict(AnalysisRequest(subject_id="a1", features={"x": 3.0}))
    assert prediction.score == 0.5
    assert prediction.reasons == ()


def test_baseline_reports_top_contributing_features() -> None:
    strategy = BaselineStrategy(weights={"amount": 0.01, "velocity": 2.0, "age": -0.5}, top_k=2)
    request = AnalysisRequest(subject_id="a1", features={"amount": 100, "velocity": 3, "age": 1})
    prediction = strategy.predict(request)
    assert prediction.score > 0.9
    assert prediction.reasons == ("velocity", "amount")


def test_baseline_is_numerically_stable() -> None:
    strategy = BaselineStrategy(weights={"x": 1.0})
    high = strategy.predict(AnalysisRequest(subject_id="a1", features={"x": 1e9}))
    low = strategy.predict(AnalysisRequest(subject_id="a1", features={"x": -1e9}))
    assert 0.99 < high.score <= 1.0
    assert 0.0 <= low.score < 0.01


def test_service_delegates_to_strategy() -> None:
    service = PredictionService(BaselineStrategy())
    assert service.model_version == "baseline-0.1.0"
    assert service.predict(AnalysisRequest(subject_id="a1")).score == 0.5
