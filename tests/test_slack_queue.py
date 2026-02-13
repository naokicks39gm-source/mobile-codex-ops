import unittest
from datetime import datetime, timezone

from apps.api.slack_queue import QueueItem, SerialTaskQueue
from packages.shared.contracts import Subscription, TaskRequest, User
from packages.shared.slack_publish import SlackPublisher


class SlackQueueTest(unittest.TestCase):
    def setUp(self) -> None:
        self.queue = SerialTaskQueue()
        self.publisher = SlackPublisher(webhook_url="")
        self.user = User(id="u1", tenant_id="t1", email="x@example.com", role="owner")
        self.sub = Subscription(
            tenant_id="t1",
            plan="starter",
            status="active",
            current_period_end=datetime.now(timezone.utc),
        )

    def _task(self, task_id: str, target: str) -> TaskRequest:
        return TaskRequest(
            task_id=task_id,
            requested_at=datetime.now(timezone.utc),
            priority="normal",
            action="update",
            target_paths=[target],
            acceptance_criteria=["ok"],
            status="queued",
        )

    def test_process_queue(self) -> None:
        self.queue.enqueue(QueueItem(channel_id="C1", task=self._task("t1", "apps/api"), actor=self.user, subscription=self.sub))
        self.queue.enqueue(QueueItem(channel_id="C1", task=self._task("t2", "apps/api"), actor=self.user, subscription=self.sub))

        first = self.queue.process_one(self.publisher)
        second = self.queue.process_one(self.publisher)

        self.assertIsNotNone(first)
        self.assertIsNotNone(second)
        self.assertEqual(self.queue.pending_count(), 0)


if __name__ == "__main__":
    unittest.main()
