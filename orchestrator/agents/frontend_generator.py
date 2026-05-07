import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "frontend_generator.md"


async def generate_frontend(state: AgentState, config: dict) -> dict:
    """Generate React + TypeScript + Ant Design frontend code."""
    analysis = state.get("requirement_analysis", {})
    openapi_spec = state.get("openapi_spec", "")

    frontend_requirements = f"""
Project: {analysis.get('project_name', 'project')}
Domain entities: {analysis.get('domain_entities', [])}
API endpoints: {analysis.get('api_endpoints', [])}
UI framework: {analysis.get('constraints', {}).get('ui_framework', 'React + Ant Design')}
"""

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{openapi_spec}}", openapi_spec
    ).replace(
        "{{frontend_requirements}}", frontend_requirements
    )

    result = await call_llm(
        system_prompt="You are a React + TypeScript engineer. Output JSON array only.",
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
        "frontend_files": files,
        "current_phase": "generate_frontend",
    }
