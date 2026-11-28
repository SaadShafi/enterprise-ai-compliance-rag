"""ASGI entry point: `uvicorn compliancerag.main:app`."""

from compliancerag.adapters.api.app import create_app

app = create_app()
