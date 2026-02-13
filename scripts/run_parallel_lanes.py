#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _sanitize(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_.-]", "-", value)


def build_run_id(source: str, task_id: str | None = None) -> str:
    base = f"source-{_sanitize(source)}-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    if task_id:
        return f"{base}-{_sanitize(task_id)}"
    return base


def _append_log(run_id: str, level: str, phase: str, message: str, source: str) -> None:
    log_dir = ROOT / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    line = {
        "timestamp": _now(),
        "run_id": run_id,
        "source": source,
        "phase": phase,
        "level": level,
        "message": message,
    }
    with (log_dir / f"{datetime.now().date().isoformat()}.ndjson").open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


def _lane_task(run_id: str, lane: str, source: str) -> dict:
    run_dir = ROOT / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "lane": lane,
        "source": source,
        "started_at": _now(),
        "status": "done",
        "artifact": str(run_dir / f"{lane}.json"),
    }
    with (run_dir / f"{lane}.json").open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    _append_log(run_id, "INFO", lane, "lane completed", source=source)
    return payload


def _integration_gate(run_id: str, expected_lanes: list[str], source: str, task_id: str | None) -> dict:
    run_dir = ROOT / "runs" / run_id
    missing = [lane for lane in expected_lanes if not (run_dir / f"{lane}.json").exists()]
    result = {
        "run_id": run_id,
        "source": source,
        "task_id": task_id,
        "checked_at": _now(),
        "expected_lanes": expected_lanes,
        "missing": missing,
        "status": "passed" if not missing else "failed",
    }
    with (run_dir / "integration_gate.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    _append_log(run_id, "INFO" if not missing else "ERROR", "integration_gate", result["status"], source=source)
    return result


def run(run_id: str | None = None, source: str = "system", task_id: str | None = None) -> int:
    effective_run_id = run_id or build_run_id(source=source, task_id=task_id)
    lanes = ["lane-a-web", "lane-b-api", "lane-c-shared", "lane-d-audit-billing"]
    _append_log(effective_run_id, "INFO", "start", "parallel run started", source=source)

    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(_lane_task, effective_run_id, lane, source) for lane in lanes]
        for f in as_completed(futures):
            f.result()

    gate = _integration_gate(effective_run_id, lanes, source=source, task_id=task_id)
    summary = ROOT / "runs" / effective_run_id / "summary.json"
    with summary.open("w", encoding="utf-8") as f:
        json.dump(gate, f, ensure_ascii=False, indent=2)
    return 0 if gate["status"] == "passed" else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default="")
    parser.add_argument("--source", default="system")
    parser.add_argument("--task-id", default="")
    args = parser.parse_args()
    run_id = args.run_id.strip() or None
    task_id = args.task_id.strip() or None
    return run(run_id=run_id, source=args.source, task_id=task_id)


if __name__ == "__main__":
    raise SystemExit(main())
