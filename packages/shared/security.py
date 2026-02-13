from __future__ import annotations

import base64
import hashlib
import hmac


class SensitiveFieldProtector:
    """Minimal placeholder for local development. Replace with managed KMS-backed encryption in production."""

    def __init__(self, secret: str) -> None:
        if len(secret) < 16:
            raise ValueError("secret must be at least 16 chars")
        self._key = hashlib.sha256(secret.encode("utf-8")).digest()

    def encrypt(self, plaintext: str) -> str:
        data = plaintext.encode("utf-8")
        mac = hmac.new(self._key, data, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(mac + data).decode("ascii")

    def decrypt(self, token: str) -> str:
        raw = base64.urlsafe_b64decode(token.encode("ascii"))
        mac, data = raw[:32], raw[32:]
        expected = hmac.new(self._key, data, hashlib.sha256).digest()
        if not hmac.compare_digest(mac, expected):
            raise ValueError("integrity check failed")
        return data.decode("utf-8")
