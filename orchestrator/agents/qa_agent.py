import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..tools.test_runner import run_backend_tests, run_frontend_tests
from ..tools.file_writer import write_file
from ..state import AgentState


async def run_tests(state: AgentState, config: dict) -> dict:
    """Execute tests and return structured results."""
    task_id = state["task_id"]
    workspace_path = Path(config["workspace_root"]) / task_id

    # Write all generated files to workspace first
    backend_files = state.get("backend_files", [])
    frontend_files = state.get("frontend_files", [])
    config_files = state.get("config_files", [])

    for f in backend_files:
        write_file(str(workspace_path / "backend"), f["path"], f["content"])

    for f in frontend_files:
        write_file(str(workspace_path / "frontend"), f["path"], f["content"])

    for f in config_files:
        write_file(str(workspace_path), f["path"], f["content"])

    # Run backend tests
    backend_results = run_backend_tests(
        str(workspace_path / "backend"),
        timeout=config.get("test_timeout", 120),
    )

    # Run frontend tests
    frontend_results = run_frontend_tests(
        str(workspace_path / "frontend"),
        timeout=config.get("test_timeout", 120),
    )

    overall_pass = (
        backend_results["failed"] == 0
        and frontend_results["failed"] == 0
        and (backend_results["total"] > 0 or frontend_results["total"] > 0)
    )

    test_results = {
        "backend": backend_results,
        "frontend": frontend_results,
        "overall_pass": overall_pass,
    }

    return {
        "test_results": test_results,
        "is_test_passed": overall_pass,
        "current_phase": "run_tests",
    }
