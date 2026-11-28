"""Settings from environment variables (prefix ML_). Secrets are never hard-coded."""

from __future__ import annotations

from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="ML_", env_file=".env", extra="ignore")

    environment: Literal["dev", "test", "prod"] = "prod"
    service_token: SecretStr | None = None
    max_body_bytes: int = 65_536

    def validate_for_runtime(self) -> None:
        """Fail fast: outside dev, the service refuses to start without a service token."""
        token = self.service_token.get_secret_value() if self.service_token else ""
        if self.environment != "dev" and len(token) < 32:
            raise ValueError("ML_SERVICE_TOKEN must be set (32+ characters) outside dev")
