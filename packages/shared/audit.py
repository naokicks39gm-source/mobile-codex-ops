from __future__ import annotations

from datetime import datetime, timezone
import hashlib


def _canonicalize(tenant_id: str, actor_user_id: str, action: str, resource: str, result: str, timestamp: datetime) -> str:
    ts = timestamp.astimezone(timezone.utc).isoformat(timespec="seconds")
    return "|".join([tenant_id, actor_user_id, action, resource, result, ts])


def compute_event_hash(tenant_id: str, actor_user_id: str, action: str, resource: str, result: str, timestamp: datetime) -> str:
    payload = _canonicalize(tenant_id, actor_user_id, action, resource, result, timestamp)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def verify_event_hash(expected_hash: str, tenant_id: str, actor_user_id: str, action: str, resource: str, result: str, timestamp: datetime) -> bool:
    return expected_hash == compute_event_hash(tenant_id, actor_user_id, action, resource, result, timestamp)
