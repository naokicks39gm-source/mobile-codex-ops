from __future__ import annotations

from typing import Literal

Role = Literal["owner", "admin", "member"]
Action = Literal["tenant_manage", "billing_manage", "task_execute", "task_view"]

_POLICY = {
    "owner": {"tenant_manage", "billing_manage", "task_execute", "task_view"},
    "admin": {"billing_manage", "task_execute", "task_view"},
    "member": {"task_view"},
}


def can(role: Role, action: Action) -> bool:
    return action in _POLICY[role]
