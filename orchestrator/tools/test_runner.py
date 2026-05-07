import json
import subprocess
import time
from pathlib import Path

from .log_parser import parse_pytest_output, parse_vitest_output


def run_backend_tests(project_path: str, timeout: int = 120) -> dict:
    """Run pytest tests and return structured results."""
    test_dir = Path(project_path) / "tests"
    if not test_dir.exists():
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": [],
            "raw_output": "No tests directory found",
            "duration_ms": 0,
        }

    start = time.time()
    try:
        result = subprocess.run(
            ["python", "-m", "pytest", "tests/", "-v", "--tb=short", "-q"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        duration_ms = int((time.time() - start) * 1000)
        raw_output = result.stdout + result.stderr

        errors = parse_pytest_output(raw_output)
        passed = raw_output.count(" PASSED")
        failed = raw_output.count(" FAILED")

        return {
            "total": passed + failed,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "raw_output": raw_output[:2000],
            "duration_ms": duration_ms,
        }
    except subprocess.TimeoutExpired:
        duration_ms = int((time.time() - start) * 1000)
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": [{"test": "timeout", "error": f"Tests timed out after {timeout}s"}],
            "raw_output": f"Timeout after {timeout}s",
            "duration_ms": duration_ms,
        }


def run_frontend_tests(project_path: str, timeout: int = 120) -> dict:
    """Run vitest tests and return structured results."""
    test_dir = Path(project_path) / "src"
    if not test_dir.exists():
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": [],
            "raw_output": "No src directory found",
            "duration_ms": 0,
        }

    start = time.time()
    try:
        result = subprocess.run(
            ["npx", "vitest", "run", "--reporter=json"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        duration_ms = int((time.time() - start) * 1000)
        raw_output = result.stdout

        try:
            data = json.loads(raw_output)
            total = data.get("numTotalTests", 0)
            passed = data.get("numPassedTests", 0)
            failed = data.get("numFailedTests", 0)
            errors = parse_vitest_output(raw_output)
        except json.JSONDecodeError:
            total = 0
            passed = 0
            failed = 0
            errors = []

        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "raw_output": raw_output[:2000],
            "duration_ms": duration_ms,
        }
    except subprocess.TimeoutExpired:
        duration_ms = int((time.time() - start) * 1000)
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "errors": [{"test": "timeout", "error": f"Tests timed out after {timeout}s"}],
            "raw_output": f"Timeout after {timeout}s",
            "duration_ms": duration_ms,
        }
