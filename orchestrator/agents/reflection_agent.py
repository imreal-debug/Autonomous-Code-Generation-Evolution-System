import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "reflection_agent.md"


async def reflect_and_fix(state: AgentState, config: dict) -> dict:
    """Analyze test failures and generate fix instructions."""
    test_results = state.get("test_results", {})
    backend_files = state.get("backend_files", [])
    frontend_files = state.get("frontend_files", [])

    source_code_context = ""
    for f in backend_files + frontend_files:
        source_code_context += f"=== {f['path']} ===\n{f['content'][:2000]}\n\n"

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{test_report}}", json.dumps(test_results, indent=2)
    ).replace(
        "{{source_code_context}}", source_code_context[:8000]
    )

    result = await call_llm(
        system_prompt="You are a senior debug expert. Output JSON only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="json",
    )

    fix_result = parse_json_response(result["content"])

    return {
        "fix_instructions": fix_result.get("fix_instructions", []),
        "retry_count": state.get("retry_count", 0) + 1,
        "current_phase": "reflect_and_fix",
        "errors": [f"Reflection: {fix_result.get('root_cause', 'Unknown')}"],
    }
