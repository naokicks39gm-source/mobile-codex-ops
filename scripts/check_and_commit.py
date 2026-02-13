#!/usr/bin/env python3
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(cmd: list[str]) -> int:
    return subprocess.run(cmd, cwd=ROOT).returncode


def main() -> int:
    if run([sys.executable, "scripts/validate_workspace.py"]) != 0:
        print("Checks failed. Commit skipped.")
        return 1

    if run(["git", "add", "."]) != 0:
        return 1
    if run(["git", "commit", "-m", "feat: bootstrap commercial-ready mobile codex ops scaffold"]) != 0:
        return 1

    print("Commit completed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
