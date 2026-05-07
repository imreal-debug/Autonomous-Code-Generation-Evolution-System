import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "requirement_parser.md"


async def parse_requirement(state: AgentState, config: dict) -> dict:
    """Parse natural language requirement into structured task DAG."""
    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace("{{requirement}}", state["requirement"])

    result = await call_llm(
        system_prompt="You are a senior product analyst. Output JSON only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="json",
    )

    analysis = parse_json_response(result["content"])

    return {
        "requirement_analysis": analysis,
        "current_phase": "parse_requirement",
    }
