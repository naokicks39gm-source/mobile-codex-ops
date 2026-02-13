#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _append_log(run_id: str, level: str, phase: str, message: str) -> None:
    log_dir = ROOT / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    line = {
        "timestamp": _now(),
        "run_id": run_id,
        "phase": phase,
        "level": level,
        "message": message,
    }
    with (log_dir / f"{datetime.now().date().isoformat()}.ndjson").open("a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


def _lane_task(run_id: str, lane: str) -> dict:
    run_dir = ROOT / "runs" / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "lane": lane,
        "started_at": _now(),
        "status": "done",
        "artifact": str(run_dir / f"{lane}.json"),
    }
    with (run_dir / f"{lane}.json").open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    _append_log(run_id, "INFO", lane, "lane completed")
    return payload


def _integration_gate(run_id: str, expected_lanes: list[str]) -> dict:
    run_dir = ROOT / "runs" / run_id
    missing = [lane for lane in expected_lanes if not (run_dir / f"{lane}.json").exists()]
    result = {
        "run_id": run_id,
        "checked_at": _now(),
        "expected_lanes": expected_lanes,
        "missing": missing,
        "status": "passed" if not missing else "failed",
    }
    with (run_dir / "integration_gate.json").open("w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    _append_log(run_id, "INFO" if not missing else "ERROR", "integration_gate", result["status"])
    return result


def run(run_id: str) -> int:
    lanes = ["lane-a-web", "lane-b-api", "lane-c-shared", "lane-d-audit-billing"]
    _append_log(run_id, "INFO", "start", "parallel run started")

    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = [ex.submit(_lane_task, run_id, lane) for lane in lanes]
        for f in as_completed(futures):
            f.result()

    gate = _integration_gate(run_id, lanes)
    summary = ROOT / "runs" / run_id / "summary.json"
    with summary.open("w", encoding="utf-8") as f:
        json.dump(gate, f, ensure_ascii=False, indent=2)
    return 0 if gate["status"] == "passed" else 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default=f"run-{datetime.now().strftime('%Y%m%d-%H%M%S')}")
    args = parser.parse_args()
    return run(args.run_id)


if __name__ == "__main__":
    raise SystemExit(main())
