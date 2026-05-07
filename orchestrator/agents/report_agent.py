import json
from pathlib import Path

from ..tools.llm_caller import call_llm
from ..tools.workspace import list_workspace_files
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "report_agent.md"


async def generate_report(state: AgentState, config: dict) -> dict:
    """Generate final delivery report."""
    task_id = state["task_id"]
    analysis = state.get("requirement_analysis", {})
    test_results = state.get("test_results", {})
    retry_count = state.get("retry_count", 0)

    files = list_workspace_files(task_id, config["workspace_root"])

    files_manifest = {
        "backend": len([f for f in files if f["path"].startswith("backend/")]),
        "frontend": len([f for f in files if f["path"].startswith("frontend/")]),
        "configs": len([f for f in files if not f["path"].startswith(("backend/", "frontend/"))]),
        "total": len(files),
    }

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{project_name}}", analysis.get("project_name", "project")
    ).replace(
        "{{requirement_analysis}}", json.dumps(analysis, indent=2)
    ).replace(
        "{{files_manifest}}", json.dumps(files_manifest, indent=2)
    ).replace(
        "{{test_results}}", json.dumps(test_results, indent=2)
    ).replace(
        "{{token_stats}}", "{}"
    ).replace(
        "{{timing_stats}}", "{}"
    ).replace(
        "{{retry_count}}", str(retry_count)
    )

    result = await call_llm(
        system_prompt="You are a technical documentation expert. Output Markdown only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="text",
    )

    report = result["content"]

    # Save report to workspace
    report_path = Path(config["workspace_root"]) / task_id / "report.md"
    report_path.write_text(report, encoding="utf-8")

    return {
        "report": report,
        "current_phase": "generate_report",
    }
