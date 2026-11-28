import math

import pytest

from compliancerag.domain.models import MAX_FEATURES, AnalysisRequest, Prediction


def test_request_rejects_blank_subject() -> None:
    with pytest.raises(ValueError, match="blank"):
        AnalysisRequest(subject_id="  ")


def test_request_rejects_non_finite_features() -> None:
    with pytest.raises(ValueError, match="finite"):
        AnalysisRequest(subject_id="a1", features={"x": math.inf})


def test_request_rejects_too_many_features() -> None:
    features = {f"f{i}": 1.0 for i in range(MAX_FEATURES + 1)}
    with pytest.raises(ValueError, match="too many"):
        AnalysisRequest(subject_id="a1", features=features)


def test_request_features_are_immutable() -> None:
    request = AnalysisRequest(subject_id="a1", features={"x": 1.0})
    with pytest.raises(TypeError):
        request.features["x"] = 2.0  # type: ignore[index]


def test_prediction_score_must_be_in_unit_interval() -> None:
    with pytest.raises(ValueError, match="score"):
        Prediction(score=1.2, reasons=(), model_version="v")
