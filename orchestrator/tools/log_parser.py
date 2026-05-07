import json
import re


def parse_pytest_output(raw_output: str) -> list[dict]:
    """Extract failed test details from pytest output."""
    errors = []
    lines = raw_output.split("\n")

    i = 0
    while i < len(lines):
        line = lines[i]
        if "FAILED" in line:
            match = re.search(r"FAILED\s+(\S+)", line)
            if match:
                test_name = match.group(1)
                error_lines = []
                j = i + 1
                while j < len(lines) and not lines[j].startswith("==="):
                    error_lines.append(lines[j])
                    j += 1

                error_msg = "\n".join(error_lines).strip()[:200]
                errors.append({
                    "test": test_name.split("::")[-1] if "::" in test_name else test_name,
                    "error": error_msg or "Unknown error",
                    "file": test_name.split("::")[0] if "::" in test_name else "",
                    "line": 0,
                })
        i += 1

    return errors


def parse_vitest_output(raw_output: str) -> list[dict]:
    """Extract failed test details from vitest JSON output."""
    errors = []
    try:
        data = json.loads(raw_output)
        for suite in data.get("testResults", []):
            for test in suite.get("assertionResults", []):
                if test.get("status") == "failed":
                    errors.append({
                        "test": test.get("fullName", "unknown"),
                        "error": (test.get("failureMessages") or ["Unknown error"])[0][:200],
                        "file": suite.get("name", ""),
                        "line": 0,
                    })
    except (json.JSONDecodeError, KeyError):
        pass
    return errors
