"""FastAPI application factory with service-to-service authentication and safe defaults."""

from __future__ import annotations

import hmac
from collections.abc import Awaitable, Callable
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Request, Response, status

from compliancerag.adapters.api.routes import build_router
from compliancerag.adapters.api.schemas import HealthResponse, PredictRequest, PredictResponse
from compliancerag.adapters.strategies.factory import build_strategy
from compliancerag.application.service import PredictionService
from compliancerag.config import Settings
from compliancerag.domain.models import AnalysisRequest

SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'",
}


def create_app(
    settings: Settings | None = None,
    service: PredictionService | None = None,
) -> FastAPI:
    settings = settings or Settings()
    settings.validate_for_runtime()
    service = service or PredictionService(build_strategy())
    expose_docs = settings.environment == "dev"

    app = FastAPI(
        title="Banking Policy and Compliance Assistant (RAG) - model service",
        version="0.1.0",
        docs_url="/docs" if expose_docs else None,
        redoc_url=None,
        openapi_url="/openapi.json" if expose_docs else None,
    )

    @app.middleware("http")
    async def limits_and_headers(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        length = request.headers.get("content-length")
        if length is not None and (not length.isdigit() or int(length) > settings.max_body_bytes):
            response = Response(status_code=413)
        else:
            response = await call_next(request)
        for header, value in SECURITY_HEADERS.items():
            response.headers.setdefault(header, value)
        return response

    def require_service_token(
        x_service_token: Annotated[str | None, Header()] = None,
    ) -> None:
        expected = settings.service_token.get_secret_value() if settings.service_token else ""
        if not expected:
            return  # only reachable in dev (validate_for_runtime enforces a token elsewhere)
        if x_service_token is None or not hmac.compare_digest(x_service_token, expected):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="invalid service token"
            )

    @app.get("/health", response_model=HealthResponse)
    def health() -> HealthResponse:
        return HealthResponse(status="ok", model_version=service.model_version)

    @app.post(
        "/v1/predict",
        response_model=PredictResponse,
        dependencies=[Depends(require_service_token)],
    )
    def predict(body: PredictRequest) -> PredictResponse:
        try:
            domain_request = AnalysisRequest(subject_id=body.subject_id, features=body.features)
        except ValueError as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        prediction = service.predict(domain_request)
        return PredictResponse(
            score=prediction.score,
            reasons=list(prediction.reasons),
            model_version=prediction.model_version,
        )

    app.include_router(build_router(), dependencies=[Depends(require_service_token)])
    return app
