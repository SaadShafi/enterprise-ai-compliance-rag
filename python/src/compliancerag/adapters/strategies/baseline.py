"""Transparent baseline model.

A deliberately simple, explainable logistic model over named features. Every project in
Enterprise AI Lab starts with a baseline so later models must beat a measured number.
The trained model for this project replaces it behind the same ModelStrategy port.
"""

from __future__ import annotations

import math
from collections.abc import Mapping

from compliancerag.domain.models import AnalysisRequest, Prediction


class BaselineStrategy:
    """Logistic score over weighted features; reasons are the top contributing features."""

    def __init__(
        self,
        weights: Mapping[str, float] | None = None,
        bias: float = 0.0,
        top_k: int = 3,
    ) -> None:
        self._weights = dict(weights or {})
        self._bias = bias
        self._top_k = top_k

    @property
    def version(self) -> str:
        return "baseline-0.1.0"

    def predict(self, request: AnalysisRequest) -> Prediction:
        contributions = {
            name: self._weights.get(name, 0.0) * value for name, value in request.features.items()
        }
        logit = self._bias + sum(contributions.values())
        score = 1.0 / (1.0 + math.exp(-max(min(logit, 50.0), -50.0)))
        top = sorted(contributions.items(), key=lambda kv: abs(kv[1]), reverse=True)
        reasons = tuple(name for name, value in top[: self._top_k] if value != 0.0)
        return Prediction(score=score, reasons=reasons, model_version=self.version)
