from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Literal

Plan = Literal["starter", "business", "enterprise"]
SubscriptionStatus = Literal["trialing", "active", "past_due", "canceled"]
Role = Literal["owner", "admin", "member"]
Priority = Literal["high", "normal", "low"]
TaskAction = Literal["create", "update", "review"]
TaskStatus = Literal["queued", "running", "done", "failed"]
AuditSource = Literal["web", "slack", "system"]
SlackSeverity = Literal["info", "error"]
SlackErrorCode = Literal[
    "invalid_signature",
    "unauthorized_role",
    "subscription_blocked",
    "invalid_command",
    "tenant_mismatch",
]


@dataclass(frozen=True)
class Tenant:
    id: str
    name: str
    plan: Plan
    status: SubscriptionStatus


@dataclass(frozen=True)
class User:
    id: str
    tenant_id: str
    email: str
    role: Role


@dataclass(frozen=True)
class Subscription:
    tenant_id: str
    plan: Plan
    status: SubscriptionStatus
    current_period_end: datetime


@dataclass(frozen=True)
class AuditEvent:
    tenant_id: str
    actor_user_id: str
    action: str
    resource: str
    result: Literal["success", "failure"]
    timestamp: datetime
    hash: str
    source: AuditSource = "web"
    source_ref: str | None = None


@dataclass(frozen=True)
class TaskRequest:
    task_id: str
    requested_at: datetime
    priority: Priority
    action: TaskAction
    target_paths: list[str]
    acceptance_criteria: list[str]
    status: TaskStatus
    notes: str | None = None


@dataclass(frozen=True)
class SlackCommandRequest:
    team_id: str
    channel_id: str
    user_id: str
    command: str
    text: str
    trigger_id: str
    timestamp: int


@dataclass(frozen=True)
class SlackAck:
    ok: bool
    accepted: bool
    task_id: str | None
    error_code: SlackErrorCode | None
    message: str


@dataclass(frozen=True)
class SlackResultMessage:
    channel_id: str
    text: str
    task_id: str
    severity: SlackSeverity


@dataclass(frozen=True)
class SlackPublishRequest:
    channel_id: str
    text: str
    task_id: str
    severity: SlackSeverity


def is_valid_transition(previous: TaskStatus, new: TaskStatus) -> bool:
    allowed = {
        "queued": {"running", "failed"},
        "running": {"done", "failed"},
        "done": set(),
        "failed": {"queued"},
    }
    return new in allowed[previous]
