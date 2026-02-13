import unittest

from packages.shared.contracts import SlackResultMessage
from packages.shared.slack_publish import SlackPublisher


class SlackPublishTest(unittest.TestCase):
    def test_dry_run_publish(self) -> None:
        publisher = SlackPublisher(webhook_url="")
        result = publisher.publish(
            SlackResultMessage(channel_id="C1", text="ok", task_id="t1", severity="info")
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["mode"], "dry-run")


if __name__ == "__main__":
    unittest.main()
