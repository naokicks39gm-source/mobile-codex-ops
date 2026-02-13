import unittest

from packages.shared.contracts import is_valid_transition


class TaskStateTest(unittest.TestCase):
    def test_status_transition(self) -> None:
        self.assertTrue(is_valid_transition("queued", "running"))
        self.assertTrue(is_valid_transition("running", "done"))
        self.assertFalse(is_valid_transition("done", "queued"))


if __name__ == "__main__":
    unittest.main()
