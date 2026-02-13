import unittest
from datetime import datetime, timezone

from apps.api.service import InMemoryTaskService, TenantIsolationError
from packages.shared.contracts import Subscription, TaskRequest, User


class TenantIsolationTest(unittest.TestCase):
    def test_cross_tenant_access_denied(self) -> None:
        service = InMemoryTaskService()
        actor = User(id="u1", tenant_id="t1", email="a@example.com", role="owner")
        sub = Subscription(tenant_id="t1", plan="starter", status="active", current_period_end=datetime.now(timezone.utc))
        task = TaskRequest(
            task_id="task1",
            requested_at=datetime.now(timezone.utc),
            priority="high",
            action="create",
            target_paths=["x"],
            acceptance_criteria=["y"],
            status="queued",
        )
        service.create_task(actor, sub, task)

        intruder = User(id="u2", tenant_id="t2", email="b@example.com", role="owner")
        with self.assertRaises(TenantIsolationError):
            service.list_tasks_for_tenant(intruder, "t1")


if __name__ == "__main__":
    unittest.main()
