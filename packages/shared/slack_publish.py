from __future__ import annotations

import json
import urllib.error
import urllib.request

from packages.shared.contracts import SlackPublishRequest, SlackResultMessage


class SlackPublishError(RuntimeError):
    pass


class SlackPublisher:
    def __init__(self, webhook_url: str = "", sender=None) -> None:
        self._webhook_url = webhook_url
        self._sender = sender or self._default_sender

    def publish(self, message: SlackResultMessage) -> dict:
        if not self._webhook_url:
            return {
                "ok": True,
                "mode": "dry-run",
                "channel_id": message.channel_id,
                "text": message.text,
                "task_id": message.task_id,
                "severity": message.severity,
            }

        payload = SlackPublishRequest(
            channel_id=message.channel_id,
            text=message.text,
            task_id=message.task_id,
            severity=message.severity,
        )
        return self._sender(self._webhook_url, payload)

    @staticmethod
    def _default_sender(webhook_url: str, payload: SlackPublishRequest) -> dict:
        body = json.dumps({"text": payload.text}, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(
            webhook_url,
            data=body,
            method="POST",
            headers={"Content-Type": "application/json; charset=utf-8"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as res:
                response_text = res.read().decode("utf-8").strip()
        except urllib.error.HTTPError as exc:
            raise SlackPublishError(f"http_error:{exc.code}") from exc
        except urllib.error.URLError as exc:
            raise SlackPublishError(f"url_error:{exc.reason}") from exc

        return {
            "ok": response_text == "ok" or response_text == "",
            "mode": "publish",
            "response": response_text,
            "task_id": payload.task_id,
            "channel_id": payload.channel_id,
        }
