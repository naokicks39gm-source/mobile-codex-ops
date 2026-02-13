from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import hmac
from typing import Literal
from urllib.parse import parse_qs

from packages.shared.contracts import Priority, SlackCommandRequest, TaskAction, TaskRequest

_SIGN_PREFIX = "v0"
DEFAULT_TARGET = "apps/api"
DEFAULT_ACCEPTANCE = ["implementation completed", "tests pass"]


@dataclass(frozen=True)
class ParsedCommand:
    action: TaskAction
    priority: Priority
    target_paths: list[str]
    notes: str


def verify_slack_signature(
    signing_secret: str,
    timestamp: str,
    raw_body: str,
    signature: str,
    now: datetime | None = None,
    tolerance_sec: int = 300,
) -> bool:
    if not timestamp or not signature or not signing_secret:
        return False
    if now is None:
        now = datetime.now(timezone.utc)

    try:
        req_ts = int(timestamp)
    except ValueError:
        return False

    age = abs(int(now.timestamp()) - req_ts)
    if age > tolerance_sec:
        return False

    base = f"{_SIGN_PREFIX}:{timestamp}:{raw_body}".encode("utf-8")
    digest = hmac.new(signing_secret.encode("utf-8"), base, hashlib.sha256).hexdigest()
    expected = f"{_SIGN_PREFIX}={digest}"
    return hmac.compare_digest(expected, signature)


def _normalize_priority(token: str) -> Priority | None:
    low = token.lower()
    if low in {"high", "normal", "low"}:
        return low  # type: ignore[return-value]
    if "優先度high" in low or "優先度:high" in low:
        return "high"
    if "優先度normal" in low or "優先度:normal" in low:
        return "normal"
    if "優先度low" in low or "優先度:low" in low:
        return "low"
    return None


def _detect_action(text: str) -> TaskAction | None:
    low = text.lower()
    if low.startswith("create ") or " 作成" in text or "追加" in text:
        return "create"
    if low.startswith("update ") or "修正" in text or "改善" in text:
        return "update"
    if low.startswith("review ") or "レビュー" in text or "確認" in text:
        return "review"
    return None


def _detect_targets(text: str) -> list[str]:
    known = ["apps/api", "apps/web", "packages/shared", "scripts", "tests", "docs"]
    targets = [k for k in known if k in text]
    return targets or [DEFAULT_TARGET]


def parse_command_text(text: str) -> ParsedCommand:
    stripped = text.strip()
    if not stripped:
        raise ValueError("command text is empty")

    tokens = stripped.split()
    first = tokens[0].lower()
    explicit_action: TaskAction | None = None
    if first in {"create", "update", "review"}:
        explicit_action = first  # type: ignore[assignment]

    if explicit_action:
        priority: Priority = "normal"
        cursor = 1
        if len(tokens) > 1:
            parsed_priority = _normalize_priority(tokens[1])
            if parsed_priority:
                priority = parsed_priority
                cursor = 2

        target_paths = [tokens[cursor]] if len(tokens) > cursor else [DEFAULT_TARGET]
        notes = " ".join(tokens[cursor + 1 :]).strip()
        return ParsedCommand(action=explicit_action, priority=priority, target_paths=target_paths, notes=notes)

    action = _detect_action(stripped)
    if action is None:
        raise ValueError("action must include create/update/review or JP synonyms")

    priority = _normalize_priority(stripped) or "normal"
    return ParsedCommand(action=action, priority=priority, target_paths=_detect_targets(stripped), notes=stripped)


def parse_slash_command_form(raw_body: str) -> SlackCommandRequest:
    q = parse_qs(raw_body, keep_blank_values=True)

    def _first(name: str) -> str:
        values = q.get(name, [""])
        return values[0]

    ts_raw = _first("timestamp") or _first("request_ts") or "0"
    try:
        timestamp = int(ts_raw)
    except ValueError:
        timestamp = 0

    return SlackCommandRequest(
        team_id=_first("team_id"),
        channel_id=_first("channel_id"),
        user_id=_first("user_id"),
        command=_first("command"),
        text=_first("text"),
        trigger_id=_first("trigger_id"),
        timestamp=timestamp,
    )


def command_to_task(request: SlackCommandRequest, now: datetime | None = None) -> TaskRequest:
    parsed = parse_command_text(request.text)
    current = now or datetime.now(timezone.utc)
    task_id = f"slack-{request.team_id}-{request.trigger_id or request.user_id}-{int(current.timestamp())}"
    return TaskRequest(
        task_id=task_id,
        requested_at=current,
        priority=parsed.priority,
        action=parsed.action,
        target_paths=parsed.target_paths,
        acceptance_criteria=list(DEFAULT_ACCEPTANCE),
        status="queued",
        notes=parsed.notes or None,
    )
