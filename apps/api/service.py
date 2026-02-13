from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from packages.shared.audit import compute_event_hash
from packages.shared.billing import is_feature_available
from packages.shared.contracts import AuditEvent, AuditSource, Subscription, TaskRequest, User


class TenantIsolationError(PermissionError):
    pass


class SubscriptionGateError(PermissionError):
    pass


@dataclass
class TaskRecord:
    tenant_id: str
    request: TaskRequest


class InMemoryTaskService:
    def __init__(self) -> None:
        self._records: list[TaskRecord] = []
        self._audit_events: list[AuditEvent] = []

    def _append_audit(
        self,
        actor: User,
        action: str,
        resource: str,
        result: str,
        source: AuditSource,
        source_ref: str | None,
    ) -> None:
        now = datetime.now(timezone.utc)
        event_hash = compute_event_hash(actor.tenant_id, actor.id, action, resource, result, now)
        self._audit_events.append(
            AuditEvent(
                tenant_id=actor.tenant_id,
                actor_user_id=actor.id,
                action=action,
                resource=resource,
                result=result,
                timestamp=now,
                hash=event_hash,
                source=source,
                source_ref=source_ref,
            )
        )

    def create_task(
        self,
        actor: User,
        subscription: Subscription,
        request: TaskRequest,
        source: AuditSource = "web",
        source_ref: str | None = None,
    ) -> TaskRequest:
        action = "task.create"
        resource = f"task/{request.task_id}"

        if not is_feature_available(subscription.status):
            self._append_audit(actor, action, resource, "failure", source=source, source_ref=source_ref)
            raise SubscriptionGateError("subscription status blocks task execution")

        if actor.tenant_id != subscription.tenant_id:
            self._append_audit(actor, action, resource, "failure", source=source, source_ref=source_ref)
            raise TenantIsolationError("cross-tenant access denied")

        self._records.append(TaskRecord(tenant_id=actor.tenant_id, request=request))
        self._append_audit(actor, action, resource, "success", source=source, source_ref=source_ref)
        return request

    def list_tasks_for_tenant(self, actor: User, tenant_id: str) -> list[TaskRequest]:
        if actor.tenant_id != tenant_id:
            raise TenantIsolationError("cross-tenant list denied")
        return [record.request for record in self._records if record.tenant_id == tenant_id]

    def audit_events(self, actor: User, tenant_id: str) -> list[AuditEvent]:
        if actor.tenant_id != tenant_id:
            raise TenantIsolationError("cross-tenant audit denied")
        return [event for event in self._audit_events if event.tenant_id == tenant_id]
