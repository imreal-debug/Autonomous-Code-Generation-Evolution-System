import ast
import subprocess
import tempfile
from pathlib import Path


def validate_python_syntax(content: str) -> dict:
    """Validate Python code syntax using ast.parse."""
    try:
        ast.parse(content)
        return {"valid": True}
    except SyntaxError as e:
        return {
            "valid": False,
            "error": str(e),
            "line": e.lineno,
        }


def validate_typescript_syntax(content: str) -> dict:
    """Validate TypeScript syntax (basic check via subprocess if tsc available)."""
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".ts", delete=False
        ) as f:
            f.write(content)
            temp_path = f.name

        result = subprocess.run(
            ["tsc", "--noEmit", "--strict", temp_path],
            capture_output=True,
            text=True,
            timeout=30,
        )
        Path(temp_path).unlink(missing_ok=True)

        if result.returncode == 0:
            return {"valid": True}
        return {"valid": False, "error": result.stderr[:500]}
    except FileNotFoundError:
        return {"valid": True, "warning": "tsc not available, skipped validation"}
    except Exception as e:
        return {"valid": False, "error": str(e)}


def run_ruff_check(file_path: str) -> dict:
    """Run ruff linter on a Python file."""
    try:
        result = subprocess.run(
            ["ruff", "check", file_path],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return {"passed": True}
        return {
            "passed": False,
            "issues": result.stdout.strip().split("\n")[:20],
        }
    except FileNotFoundError:
        return {"passed": True, "warning": "ruff not available"}
    except Exception as e:
        return {"passed": False, "error": str(e)}


def run_eslint_check(file_path: str) -> dict:
    """Run eslint on a TypeScript file."""
    try:
        result = subprocess.run(
            ["eslint", file_path],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if result.returncode == 0:
            return {"passed": True}
        return {
            "passed": False,
            "issues": result.stdout.strip().split("\n")[:20],
        }
    except FileNotFoundError:
        return {"passed": True, "warning": "eslint not available"}
    except Exception as e:
        return {"passed": False, "error": str(e)}
