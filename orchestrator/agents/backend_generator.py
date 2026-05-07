import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "backend_generator.md"


async def generate_backend(state: AgentState, config: dict) -> dict:
    """Generate complete FastAPI backend code."""
    domain_models = state.get("domain_models", {})
    analysis = state.get("requirement_analysis", {})
    openapi_spec = state.get("openapi_spec", "")
    project_name = analysis.get("project_name", "project")

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{openapi_spec}}", openapi_spec
    ).replace(
        "{{domain_models_files}}", json.dumps(domain_models.get("files", []), indent=2)
    ).replace(
        "{{project_name}}", project_name
    )

    result = await call_llm(
        system_prompt="You are a senior FastAPI engineer. Output JSON array only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        max_tokens=8192,
        response_format="json",
    )

    files = parse_json_response(result["content"])

    return {
        "backend_files": files,
        "current_phase": "generate_backend",
    }
