import unittest
from datetime import datetime, timezone

from apps.api.service import InMemoryTaskService, SubscriptionGateError
from packages.shared.contracts import Subscription, TaskRequest, User


class ServiceSubscriptionBlockTest(unittest.TestCase):
    def test_blocked_subscription_records_failure_audit(self) -> None:
        service = InMemoryTaskService()
        actor = User(id="u1", tenant_id="t1", email="a@example.com", role="owner")
        sub = Subscription(tenant_id="t1", plan="starter", status="past_due", current_period_end=datetime.now(timezone.utc))
        task = TaskRequest(
            task_id="task1",
            requested_at=datetime.now(timezone.utc),
            priority="high",
            action="create",
            target_paths=["apps/api"],
            acceptance_criteria=["ok"],
            status="queued",
        )

        with self.assertRaises(SubscriptionGateError):
            service.create_task(actor, sub, task, source="slack", source_ref="tr1")

        events = service.audit_events(actor, "t1")
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].result, "failure")
        self.assertEqual(events[0].source, "slack")


if __name__ == "__main__":
    unittest.main()
