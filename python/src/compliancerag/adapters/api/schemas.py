"""API schemas (DTOs). Kept separate from domain models so the API can evolve safely."""

from __future__ import annotations

import math

from pydantic import BaseModel, ConfigDict, Field, field_validator

from compliancerag.domain.models import MAX_FEATURES


class PredictRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    subject_id: str = Field(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._-]+$")
    features: dict[str, float] = Field(default_factory=dict, max_length=MAX_FEATURES)

    @field_validator("features")
    @classmethod
    def finite_values(cls, value: dict[str, float]) -> dict[str, float]:
        for name, number in value.items():
            if len(name) > 64:
                raise ValueError("feature names must be at most 64 characters")
            if not math.isfinite(number):
                raise ValueError("feature values must be finite numbers")
        return value


class PredictResponse(BaseModel):
    score: float
    reasons: list[str]
    model_version: str


class HealthResponse(BaseModel):
    status: str
    model_version: str
