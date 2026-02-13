#!/usr/bin/env python3
from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DIRS = [
    "apps/web",
    "apps/api",
    "packages/shared",
    "infra",
    "docs",
    "logs",
    "runs",
    "inbox",
    "templates",
]

REQUIRED_FILES = [
    "README.md",
    ".gitignore",
    "scripts/run_parallel_lanes.py",
    "scripts/validate_workspace.py",
    "apps/api/slack_api.py",
    "apps/api/slack_queue.py",
    "packages/shared/slack_command.py",
    "packages/shared/slack_publish.py",
]

TEMPLATE_FILES = [
    "templates/task_create.json",
    "templates/task_update.json",
    "templates/task_review.json",
]


def check_layout() -> list[str]:
    errors: list[str] = []
    for d in REQUIRED_DIRS:
        if not (ROOT / d).is_dir():
            errors.append(f"missing dir: {d}")
    for f in REQUIRED_FILES:
        if not (ROOT / f).is_file():
            errors.append(f"missing file: {f}")
    return errors


def check_templates() -> list[str]:
    errors: list[str] = []
    required_keys = {
        "task_id",
        "requested_at",
        "priority",
        "action",
        "target_paths",
        "acceptance_criteria",
        "status",
    }
    for rel in TEMPLATE_FILES:
        p = ROOT / rel
        if not p.exists():
            errors.append(f"missing template: {rel}")
            continue
        data = json.loads(p.read_text(encoding="utf-8"))
        missing = required_keys - set(data.keys())
        if missing:
            errors.append(f"template {rel} missing keys: {sorted(missing)}")
    return errors


def run_tests() -> int:
    cmd = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"]
    return subprocess.run(cmd, cwd=ROOT).returncode


def run_parallel_check() -> int:
    cmd = [sys.executable, "scripts/run_parallel_lanes.py", "--run-id", "validation-run", "--source", "system"]
    return subprocess.run(cmd, cwd=ROOT).returncode


def main() -> int:
    errors = []
    errors.extend(check_layout())
    errors.extend(check_templates())

    if errors:
        print("[layout/template checks failed]")
        for e in errors:
            print("-", e)
        return 1

    if run_tests() != 0:
        print("[tests failed]")
        return 1

    if run_parallel_check() != 0:
        print("[parallel lane check failed]")
        return 1

    print("[all checks passed]", datetime.now().isoformat(timespec="seconds"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
