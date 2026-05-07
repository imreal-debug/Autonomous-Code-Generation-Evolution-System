import subprocess
import time


def execute_command(
    command: str,
    cwd: str,
    timeout: int = 120,
    env: dict | None = None,
) -> dict:
    """Execute a shell command in the specified directory."""
    import os

    full_env = os.environ.copy()
    if env:
        full_env.update(env)

    start = time.time()
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=full_env,
        )
        duration_ms = int((time.time() - start) * 1000)
        return {
            "returncode": result.returncode,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "duration_ms": duration_ms,
        }
    except subprocess.TimeoutExpired:
        duration_ms = int((time.time() - start) * 1000)
        return {
            "returncode": -1,
            "stdout": "",
            "stderr": f"Command timed out after {timeout}s",
            "duration_ms": duration_ms,
        }
