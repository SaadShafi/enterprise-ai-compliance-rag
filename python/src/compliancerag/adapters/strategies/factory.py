"""Chooses the model strategy served by /v1/predict."""

from compliancerag.adapters.strategies.baseline import BaselineStrategy
from compliancerag.domain.ports import ModelStrategy


def build_strategy() -> ModelStrategy:
    return BaselineStrategy()
