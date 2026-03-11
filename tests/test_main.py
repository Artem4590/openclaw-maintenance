# ruff: noqa: E402
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from main import main

EXPECTED_OUTPUT = "Hello from openclaw-maintenance!"


def test_main_runs_without_error() -> None:
    main()


def test_main_prints_expected_output(capsys) -> None:
    main()
    captured = capsys.readouterr()
    assert captured.out.strip() == EXPECTED_OUTPUT


def test_cli_entrypoint_smoke() -> None:
    result = subprocess.run(
        [sys.executable, "main.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0
    assert result.stdout.strip() == EXPECTED_OUTPUT
