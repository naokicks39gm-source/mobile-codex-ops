import unittest
from datetime import datetime, timezone

from packages.shared.audit import compute_event_hash, verify_event_hash


class AuditTest(unittest.TestCase):
    def test_hash_integrity(self) -> None:
        ts = datetime(2026, 2, 13, tzinfo=timezone.utc)
        h = compute_event_hash("t1", "u1", "task.create", "task/1", "success", ts)
        self.assertTrue(verify_event_hash(h, "t1", "u1", "task.create", "task/1", "success", ts))
        self.assertFalse(verify_event_hash(h, "t1", "u1", "task.create", "task/2", "success", ts))


if __name__ == "__main__":
    unittest.main()
