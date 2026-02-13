"""API scaffold entrypoint.

In production, wire this module to FastAPI/ASGI and persistence adapters.
"""

import os

from apps.api.service import InMemoryTaskService
from apps.api.slack_api import SlackCommandAPI
from apps.api.slack_queue import SerialTaskQueue
from packages.shared.slack_publish import SlackPublisher


def build_service() -> InMemoryTaskService:
    return InMemoryTaskService()


def build_slack_api(service: InMemoryTaskService | None = None) -> SlackCommandAPI:
    task_service = service or build_service()
    return SlackCommandAPI(
        signing_secret=os.environ.get("SLACK_SIGNING_SECRET", ""),
        allowed_team_id=os.environ.get("SLACK_ALLOWED_TEAM_ID", ""),
        task_service=task_service,
        queue=SerialTaskQueue(),
        publisher=SlackPublisher(webhook_url=os.environ.get("SLACK_WEBHOOK_URL", "")),
    )
