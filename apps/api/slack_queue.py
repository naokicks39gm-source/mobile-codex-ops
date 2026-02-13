from __future__ import annotations

from dataclasses import dataclass

from packages.shared.contracts import SlackResultMessage, Subscription, TaskRequest, User
from packages.shared.slack_publish import SlackPublisher
from scripts.run_parallel_lanes import build_run_id, run


@dataclass
class QueueItem:
    channel_id: str
    task: TaskRequest
    actor: User
    subscription: Subscription


class SerialTaskQueue:
    def __init__(self) -> None:
        self._items: list[QueueItem] = []
        self._active_targets: set[str] = set()

    def enqueue(self, item: QueueItem) -> None:
        self._items.append(item)

    def pending_count(self) -> int:
        return len(self._items)

    def process_one(self, publisher: SlackPublisher) -> dict | None:
        for idx, item in enumerate(self._items):
            targets = set(item.task.target_paths)
            if targets & self._active_targets:
                continue

            self._active_targets |= targets
            self._items.pop(idx)
            try:
                run_id = build_run_id(source="slack", task_id=item.task.task_id)
                rc = run(run_id=run_id, source="slack", task_id=item.task.task_id)
                status = "done" if rc == 0 else "failed"
                text = f"task_id={item.task.task_id} status={status} run_id={run_id}"
                publish_result = publisher.publish(
                    SlackResultMessage(
                        channel_id=item.channel_id,
                        text=text,
                        task_id=item.task.task_id,
                        severity="info" if rc == 0 else "error",
                    )
                )
                return {"ok": rc == 0, "task_id": item.task.task_id, "status": status, "publish": publish_result}
            finally:
                self._active_targets -= targets
        return None
