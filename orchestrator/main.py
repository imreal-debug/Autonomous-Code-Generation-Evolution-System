import uuid
from typing import Annotated
from operator import add

from langgraph.graph import END, START, StateGraph
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .state import AgentState
from .config import Config
from .agents.requirement_parser import parse_requirement
from .agents.domain_modeler import model_domain
from .agents.contract_generator import generate_contract
from .agents.backend_generator import generate_backend
from .agents.frontend_generator import generate_frontend
from .agents.config_generator import generate_config
from .agents.qa_agent import run_tests
from .agents.reflection_agent import reflect_and_fix
from .agents.report_agent import generate_report
from .tools.workspace import create_workspace, save_state
from .api.routes import router as api_router


config = Config.from_env()


# Task store for tracking running tasks
task_store: dict[str, dict] = {}


def make_node(fn):
    """Wrap an agent function into a LangGraph node."""
    async def node(state: AgentState) -> dict:
        task_id = state["task_id"]
        if task_id in task_store:
            task_store[task_id]["current_phase"] = state.get("current_phase", "")
            task_store[task_id]["retry_count"] = state.get("retry_count", 0)

        try:
            result = await fn(state, {
                "llm": config.llm,
                "workspace_root": config.workspace_root,
                "test_timeout": config.test_timeout,
            })
            if task_id in task_store:
                task_store[task_id]["phases"].append({
                    "name": result.get("current_phase", ""),
                    "status": "completed",
                })
            return result
        except Exception as e:
            if task_id in task_store:
                task_store[task_id]["errors"].append(str(e))
            return {"errors": [str(e)]}

    return node


def after_test_route(state: AgentState) -> str:
    """Conditional routing after test execution."""
    if state.get("is_test_passed", False):
        return "generate_report"
    elif state.get("retry_count", 0) >= state.get("max_retries", config.max_retries):
        return "generate_report"
    else:
        return "reflect_and_fix"


# Build the graph
graph = StateGraph(AgentState)

# Add nodes
graph.add_node("parse_requirement", make_node(parse_requirement))
graph.add_node("model_domain", make_node(model_domain))
graph.add_node("generate_contract", make_node(generate_contract))
graph.add_node("generate_backend", make_node(generate_backend))
graph.add_node("generate_frontend", make_node(generate_frontend))
graph.add_node("generate_config", make_node(generate_config))
graph.add_node("run_tests", make_node(run_tests))
graph.add_node("reflect_and_fix", make_node(reflect_and_fix))
graph.add_node("generate_report", make_node(generate_report))

# Add edges
graph.add_edge(START, "parse_requirement")
graph.add_edge("parse_requirement", "model_domain")
graph.add_edge("model_domain", "generate_contract")
graph.add_edge("generate_contract", "generate_backend")
graph.add_edge("generate_contract", "generate_frontend")
graph.add_edge("generate_backend", "generate_config")
graph.add_edge("generate_frontend", "generate_config")
graph.add_edge("generate_config", "run_tests")
graph.add_conditional_edges(
    "run_tests",
    after_test_route,
    {
        "generate_report": "generate_report",
        "reflect_and_fix": "reflect_and_fix",
    },
)
graph.add_edge("reflect_and_fix", "generate_backend")
graph.add_edge("reflect_and_fix", "generate_frontend")
graph.add_edge("generate_report", END)

# Compile the graph
compiled_graph = graph.compile()


async def run_task(task_id: str, requirement: str, max_retries: int = 3) -> dict:
    """Run the full agent pipeline for a task."""
    create_workspace(task_id, config.workspace_root)

    task_store[task_id] = {
        "task_id": task_id,
        "status": "running",
        "current_phase": "parse_requirement",
        "phases": [],
        "retry_count": 0,
        "errors": [],
    }

    initial_state: AgentState = {
        "requirement": requirement,
        "task_id": task_id,
        "retry_count": 0,
        "max_retries": max_retries,
        "is_test_passed": False,
        "current_phase": "parse_requirement",
        "backend_files": [],
        "frontend_files": [],
        "config_files": [],
        "errors": [],
    }

    try:
        final_state = await compiled_graph.ainvoke(initial_state)

        task_store[task_id]["status"] = "completed"
        task_store[task_id]["report"] = final_state.get("report", "")
        task_store[task_id]["test_results"] = final_state.get("test_results", {})

        save_state(task_id, task_store[task_id], config.workspace_root)

        return final_state
    except Exception as e:
        task_store[task_id]["status"] = "failed"
        task_store[task_id]["errors"].append(str(e))
        save_state(task_id, task_store[task_id], config.workspace_root)
        raise


# FastAPI application
app = FastAPI(title="ACGES - Autonomous Code Generation & Evolution System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inject task_store into routes
app.state.task_store = task_store
app.state.run_task = run_task
app.state.config = config

app.include_router(api_router, prefix="/api")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
