import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "domain_modeler.md"


async def model_domain(state: AgentState, config: dict) -> dict:
    """Generate domain models, DTOs, and enums."""
    analysis = state["requirement_analysis"]
    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")

    user_prompt = prompt_template.replace(
        "{{project_name}}", analysis.get("project_name", "project")
    ).replace(
        "{{domain_entities}}", json.dumps(analysis.get("domain_entities", []))
    ).replace(
        "{{api_endpoints}}", json.dumps(analysis.get("api_endpoints", []))
    ).replace(
        "{{constraints}}", json.dumps(analysis.get("constraints", {}))
    )

    result = await call_llm(
        system_prompt="You are a senior Python engineer. Output JSON array only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="json",
    )

    files = parse_json_response(result["content"])

    return {
        "domain_models": {"files": files, "analysis": analysis},
        "backend_files": files,
        "current_phase": "model_domain",
    }
