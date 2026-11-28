"""Ports: the interfaces the domain needs. Adapters implement them (Strategy pattern)."""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from compliancerag.domain.models import AnalysisRequest, Prediction


@runtime_checkable
class ModelStrategy(Protocol):
    """Any model (baseline, gradient boosting, deep network, LLM) that can score a request."""

    @property
    def version(self) -> str: ...

    def predict(self, request: AnalysisRequest) -> Prediction: ...
