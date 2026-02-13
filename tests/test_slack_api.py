import hashlib
import hmac
import unittest
from datetime import datetime, timezone

from apps.api.service import InMemoryTaskService
from apps.api.slack_api import SlackCommandAPI
from apps.api.slack_queue import SerialTaskQueue
from packages.shared.contracts import Subscription, User
from packages.shared.slack_publish import SlackPublisher


def sign(secret: str, ts: str, body: str) -> str:
    base = f"v0:{ts}:{body}".encode("utf-8")
    return "v0=" + hmac.new(secret.encode("utf-8"), base, hashlib.sha256).hexdigest()


class SlackApiTest(unittest.TestCase):
    def setUp(self) -> None:
        self.secret = "0123456789abcdef"
        self.service = InMemoryTaskService()
        self.api = SlackCommandAPI(
            signing_secret=self.secret,
            allowed_team_id="T1",
            task_service=self.service,
            queue=SerialTaskQueue(),
            publisher=SlackPublisher(webhook_url=""),
        )
        self.owner = User(id="u1", tenant_id="tenant1", email="a@example.com", role="owner")
        self.member = User(id="u2", tenant_id="tenant1", email="b@example.com", role="member")
        self.sub_active = Subscription(
            tenant_id="tenant1",
            plan="starter",
            status="active",
            current_period_end=datetime.now(timezone.utc),
        )

    def test_accept_valid_command(self) -> None:
        ts = str(int(datetime.now(timezone.utc).timestamp()))
        body = f"team_id=T1&channel_id=C1&user_id=U1&command=%2Fcodexops&text=create+high+apps%2Fapi&trigger_id=tr1&timestamp={ts}"
        headers = {
            "X-Slack-Signature": sign(self.secret, ts, body),
            "X-Slack-Request-Timestamp": ts,
        }

        code, ack = self.api.post_slack_commands(headers=headers, raw_body=body, actor=self.owner, subscription=self.sub_active)
        self.assertEqual(code, 200)
        self.assertTrue(ack["accepted"])
        self.assertIsNotNone(ack["task_id"])

    def test_reject_invalid_signature(self) -> None:
        ts = str(int(datetime.now(timezone.utc).timestamp()))
        body = f"team_id=T1&channel_id=C1&user_id=U1&command=%2Fcodexops&text=create+high+apps%2Fapi&trigger_id=tr1&timestamp={ts}"
        headers = {
            "X-Slack-Signature": "v0=bad",
            "X-Slack-Request-Timestamp": ts,
        }
        code, ack = self.api.post_slack_commands(headers=headers, raw_body=body, actor=self.owner, subscription=self.sub_active)
        self.assertEqual(code, 401)
        self.assertEqual(ack["error_code"], "invalid_signature")

    def test_reject_member_role(self) -> None:
        ts = str(int(datetime.now(timezone.utc).timestamp()))
        body = f"team_id=T1&channel_id=C1&user_id=U2&command=%2Fcodexops&text=update+normal+apps%2Fweb&trigger_id=tr2&timestamp={ts}"
        headers = {
            "X-Slack-Signature": sign(self.secret, ts, body),
            "X-Slack-Request-Timestamp": ts,
        }

        code, ack = self.api.post_slack_commands(headers=headers, raw_body=body, actor=self.member, subscription=self.sub_active)
        self.assertEqual(code, 403)
        self.assertEqual(ack["error_code"], "unauthorized_role")


if __name__ == "__main__":
    unittest.main()
