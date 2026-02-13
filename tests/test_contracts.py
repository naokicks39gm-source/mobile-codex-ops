import unittest
from datetime import datetime, timezone

from packages.shared.contracts import Subscription, TaskRequest, Tenant, User


class ContractsTest(unittest.TestCase):
    def test_contract_instances(self) -> None:
        tenant = Tenant(id="t1", name="Tenant A", plan="starter", status="active")
        user = User(id="u1", tenant_id="t1", email="u@example.com", role="owner")
        sub = Subscription(tenant_id="t1", plan="starter", status="active", current_period_end=datetime.now(timezone.utc))
        task = TaskRequest(
            task_id="x",
            requested_at=datetime.now(timezone.utc),
            priority="high",
            action="create",
            target_paths=["apps/api"],
            acceptance_criteria=["ok"],
            status="queued",
        )
        self.assertEqual(tenant.id, "t1")
        self.assertEqual(user.tenant_id, sub.tenant_id)
        self.assertEqual(task.action, "create")


if __name__ == "__main__":
    unittest.main()
