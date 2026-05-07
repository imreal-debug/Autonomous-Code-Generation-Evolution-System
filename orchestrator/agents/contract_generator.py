import json
from pathlib import Path

from ..tools.llm_caller import call_llm
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "contract_generator.md"


async def generate_contract(state: AgentState, config: dict) -> dict:
    """Generate OpenAPI 3.0 specification."""
    domain_models = state.get("domain_models", {})
    analysis = state.get("requirement_analysis", {})

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{domain_models_json}}", json.dumps(domain_models, indent=2)
    ).replace(
        "{{api_endpoints_json}}", json.dumps(analysis.get("api_endpoints", []), indent=2)
    )

    result = await call_llm(
        system_prompt="You are an API design expert. Output valid YAML only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="text",
    )

    content = result["content"]
    if content.startswith("```"):
        lines = content.split("\n")
        content = "\n".join(lines[1:-1])

    return {
        "openapi_spec": content,
        "current_phase": "generate_contract",
    }
