"""API scaffold entrypoint.

In production, wire this module to FastAPI/ASGI and persistence adapters.
"""

from apps.api.service import InMemoryTaskService


def build_service() -> InMemoryTaskService:
    return InMemoryTaskService()
