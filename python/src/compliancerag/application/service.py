"""Prediction use case."""

from __future__ import annotations

import logging

from compliancerag.domain.models import AnalysisRequest, Prediction
from compliancerag.domain.ports import ModelStrategy

logger = logging.getLogger(__name__)


class PredictionService:
    """Runs the configured model strategy. Swapping models never touches this class."""

    def __init__(self, strategy: ModelStrategy) -> None:
        self._strategy = strategy

    @property
    def model_version(self) -> str:
        return self._strategy.version

    def predict(self, request: AnalysisRequest) -> Prediction:
        prediction = self._strategy.predict(request)
        logger.info(
            "prediction model=%s score=%.4f features=%d",
            prediction.model_version,
            prediction.score,
            len(request.features),
        )
        return prediction
