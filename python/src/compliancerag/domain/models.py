"""Domain models for the question analysis use case."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

MAX_FEATURES = 200


@dataclass(frozen=True, slots=True)
class AnalysisRequest:
    """A question to analyse, with its numeric features."""

    subject_id: str
    features: Mapping[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.subject_id or not self.subject_id.strip():
            raise ValueError("subject_id must not be blank")
        if len(self.features) > MAX_FEATURES:
            raise ValueError(f"too many features (max {MAX_FEATURES})")
        if any(not math.isfinite(v) for v in self.features.values()):
            raise ValueError("feature values must be finite numbers")
        object.__setattr__(self, "features", MappingProxyType(dict(self.features)))


@dataclass(frozen=True, slots=True)
class Prediction:
    """Model output: a score in [0, 1], human-readable reasons and the model version."""

    score: float
    reasons: tuple[str, ...]
    model_version: str

    def __post_init__(self) -> None:
        if not 0.0 <= self.score <= 1.0:
            raise ValueError("score must be within [0, 1]")
