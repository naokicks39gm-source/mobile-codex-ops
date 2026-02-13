import hashlib
import hmac
import unittest

from packages.shared.slack_command import verify_slack_signature


class SlackSignatureTest(unittest.TestCase):
    def test_valid_signature(self) -> None:
        secret = "0123456789abcdef"
        timestamp = "1700000000"
        body = "team_id=T1&channel_id=C1&user_id=U1&command=%2Fcodexops&text=create+high+apps%2Fapi"
        base = f"v0:{timestamp}:{body}".encode("utf-8")
        sig = "v0=" + hmac.new(secret.encode("utf-8"), base, hashlib.sha256).hexdigest()

        self.assertTrue(
            verify_slack_signature(
                signing_secret=secret,
                timestamp=timestamp,
                raw_body=body,
                signature=sig,
                tolerance_sec=10**9,
            )
        )

    def test_invalid_signature(self) -> None:
        self.assertFalse(verify_slack_signature("secret", "1700000000", "a=1", "v0=bad", tolerance_sec=10**9))


if __name__ == "__main__":
    unittest.main()
