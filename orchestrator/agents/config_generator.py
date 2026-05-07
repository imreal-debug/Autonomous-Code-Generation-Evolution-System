import json
from pathlib import Path

from ..tools.llm_caller import call_llm, parse_json_response
from ..state import AgentState


PROMPT_PATH = Path(__file__).parent.parent / "prompts" / "config_generator.md"


async def generate_config(state: AgentState, config: dict) -> dict:
    """Generate Docker and deployment configuration files."""
    analysis = state.get("requirement_analysis", {})
    constraints = analysis.get("constraints", {})

    backend_stack = f"FastAPI + SQLAlchemy + {constraints.get('database', 'SQLite')}"
    frontend_stack = f"React + TypeScript + Ant Design + Vite"
    project_structure = f"""
backend/
  app/
    main.py, database.py, models/, schemas/, routers/, services/
  tests/
  requirements.txt
frontend/
  src/
    components/, pages/, services/, types/
  package.json
  vite.config.ts
"""

    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")
    user_prompt = prompt_template.replace(
        "{{backend_stack}}", backend_stack
    ).replace(
        "{{frontend_stack}}", frontend_stack
    ).replace(
        "{{project_structure}}", project_structure
    )

    result = await call_llm(
        system_prompt="You are a DevOps engineer. Output JSON array only.",
        user_prompt=user_prompt,
        provider=config["llm"].provider,
        model=config["llm"].model,
        api_key=config["llm"].api_key,
        temperature=config["llm"].temperature,
        response_format="json",
    )

    files = parse_json_response(result["content"])

    return {
        "config_files": files,
        "current_phase": "generate_config",
    }
