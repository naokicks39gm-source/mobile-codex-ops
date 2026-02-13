from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

from apps.api.service import InMemoryTaskService, SubscriptionGateError, TenantIsolationError
from apps.api.slack_queue import QueueItem, SerialTaskQueue
from packages.shared.authz import can
from packages.shared.contracts import SlackAck, Subscription, User
from packages.shared.slack_command import command_to_task, parse_slash_command_form, verify_slack_signature
from packages.shared.slack_publish import SlackPublisher


@dataclass(frozen=True)
class TeamBinding:
    team_id: str
    tenant_id: str
    channel_id: str


class SlackCommandAPI:
    def __init__(
        self,
        signing_secret: str,
        allowed_team_id: str,
        task_service: InMemoryTaskService,
        queue: SerialTaskQueue,
        publisher: SlackPublisher,
    ) -> None:
        self._signing_secret = signing_secret
        self._allowed_team_id = allowed_team_id
        self._task_service = task_service
        self._queue = queue
        self._publisher = publisher

    def post_slack_commands(self, headers: dict[str, str], raw_body: str, actor: User, subscription: Subscription) -> tuple[int, dict[str, Any]]:
        signature = headers.get("X-Slack-Signature", "")
        timestamp = headers.get("X-Slack-Request-Timestamp", "")

        if not verify_slack_signature(self._signing_secret, timestamp, raw_body, signature):
            ack = SlackAck(ok=False, accepted=False, task_id=None, error_code="invalid_signature", message="invalid slack signature")
            return 401, ack.__dict__

        command = parse_slash_command_form(raw_body)
        if command.team_id != self._allowed_team_id:
            ack = SlackAck(ok=False, accepted=False, task_id=None, error_code="tenant_mismatch", message="team not allowed")
            return 403, ack.__dict__

        if not can(actor.role, "task_execute"):
            ack = SlackAck(ok=False, accepted=False, task_id=None, error_code="unauthorized_role", message="role is not allowed")
            return 403, ack.__dict__

        try:
            task = command_to_task(command, now=datetime.now(timezone.utc))
        except ValueError:
            ack = SlackAck(ok=False, accepted=False, task_id=None, error_code="invalid_command", message="invalid command format")
            return 422, ack.__dict__

        try:
            self._task_service.create_task(
                actor=actor,
                subscription=subscription,
                request=task,
                source="slack",
                source_ref=command.trigger_id or None,
            )
        except SubscriptionGateError:
            ack = SlackAck(ok=False, accepted=False, task_id=task.task_id, error_code="subscription_blocked", message="subscription blocked")
            return 402, ack.__dict__
        except TenantIsolationError:
            ack = SlackAck(ok=False, accepted=False, task_id=task.task_id, error_code="tenant_mismatch", message="tenant mismatch")
            return 403, ack.__dict__

        self._queue.enqueue(QueueItem(channel_id=command.channel_id, task=task, actor=actor, subscription=subscription))
        ack = SlackAck(ok=True, accepted=True, task_id=task.task_id, error_code=None, message="accepted")
        return 200, ack.__dict__

    def post_slack_results(self) -> tuple[int, dict[str, Any]]:
        result = self._queue.process_one(self._publisher)
        if result is None:
            return 200, {"ok": True, "processed": False, "message": "no runnable task"}
        return 200, {"ok": True, "processed": True, "result": result}
