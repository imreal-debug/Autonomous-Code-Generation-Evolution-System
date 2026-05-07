from typing import Annotated, TypedDict
from operator import add


class AgentState(TypedDict, total=False):
    # Input
    requirement: str
    task_id: str

    # Intermediate outputs
    requirement_analysis: dict
    domain_models: dict
    openapi_spec: str
    backend_files: Annotated[list[dict], add]
    frontend_files: Annotated[list[dict], add]
    config_files: Annotated[list[dict], add]
    test_results: dict
    fix_instructions: list[dict]
    report: str

    # Control flow
    retry_count: int
    max_retries: int
    is_test_passed: bool
    current_phase: str
    errors: Annotated[list[str], add]


PHASES = [
    "parse_requirement",
    "model_domain",
    "generate_contract",
    "generate_backend",
    "generate_frontend",
    "generate_config",
    "run_tests",
    "reflect_and_fix",
    "generate_report",
]
