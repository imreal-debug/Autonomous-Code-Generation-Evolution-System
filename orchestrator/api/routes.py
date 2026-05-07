import uuid
import asyncio
import json
from datetime import datetime

from fastapi import APIRouter, Request, HTTPException
from fastapi.responses import StreamingResponse

from ..tools.workspace import list_workspace_files, read_workspace_file
from ..state import PHASES


router = APIRouter()


@router.post("/tasks")
async def create_task(request: Request):
    """Submit a new task for code generation."""
    body = await request.json()
    requirement = body.get("requirement", "")
    options = body.get("options", {})

    if not requirement:
        raise HTTPException(status_code=400, detail="Requirement is required")

    task_id = uuid.uuid4().hex[:8]
    max_retries = options.get("max_retries", 3)

    # Start task in background
    run_task = request.app.state.run_task
    asyncio.create_task(run_task(task_id, requirement, max_retries))

    return {
        "task_id": task_id,
        "status": "accepted",
        "message": "Task submitted, processing",
        "created_at": datetime.utcnow().isoformat() + "Z",
    }


@router.get("/tasks/{task_id}")
async def get_task_status(task_id: str, request: Request):
    """Query task status and current phase."""
    task_store = request.app.state.task_store
    task = task_store.get(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    completed = len([p for p in task.get("phases", []) if p["status"] == "completed"])
    total = len(PHASES)

    return {
        "task_id": task_id,
        "status": task["status"],
        "current_phase": task["current_phase"],
        "progress": {
            "total_phases": total,
            "completed_phases": completed,
            "percentage": int(completed / total * 100) if total > 0 else 0,
        },
        "phases": [
            {
                "name": p["name"],
                "status": p["status"],
                "duration_ms": p.get("duration_ms"),
            }
            for p in task.get("phases", [])
        ],
        "retry_count": task.get("retry_count", 0),
        "errors": task.get("errors", []),
    }


@router.get("/tasks/{task_id}/files")
async def list_files(task_id: str, request: Request):
    """List generated files for a task."""
    config = request.app.state.config
    try:
        files = list_workspace_files(task_id, config.workspace_root)
        return {"task_id": task_id, "files": files}
    except Exception:
        raise HTTPException(status_code=404, detail="Task workspace not found")


@router.get("/tasks/{task_id}/file")
async def get_file(task_id: str, path: str, request: Request):
    """Get content of a specific file."""
    config = request.app.state.config
    try:
        content = read_workspace_file(task_id, path, config.workspace_root)
        return {"task_id": task_id, "path": path, "content": content}
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="File not found")


@router.get("/tasks/{task_id}/report")
async def get_report(task_id: str, request: Request):
    """Get the delivery report for a task."""
    task_store = request.app.state.task_store
    config = request.app.state.config
    task = task_store.get(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    try:
        report = read_workspace_file(task_id, "report.md", config.workspace_root)
    except FileNotFoundError:
        report = task.get("report", "")

    test_results = task.get("test_results", {})
    return {
        "task_id": task_id,
        "status": task["status"],
        "report_markdown": report,
        "test_summary": {
            "total": test_results.get("backend", {}).get("total", 0)
            + test_results.get("frontend", {}).get("total", 0),
            "passed": test_results.get("backend", {}).get("passed", 0)
            + test_results.get("frontend", {}).get("passed", 0),
            "failed": test_results.get("backend", {}).get("failed", 0)
            + test_results.get("frontend", {}).get("failed", 0),
        },
    }


@router.get("/tasks/{task_id}/stream")
async def stream_progress(task_id: str, request: Request):
    """SSE endpoint for real-time progress updates."""
    task_store = request.app.state.task_store

    async def event_generator():
        while True:
            task = task_store.get(task_id)
            if not task:
                yield f"data: {json.dumps({'error': 'Task not found'})}\n\n"
                break

            yield f"data: {json.dumps({
                'task_id': task_id,
                'status': task['status'],
                'current_phase': task['current_phase'],
                'retry_count': task.get('retry_count', 0),
                'errors': task.get('errors', []),
            })}\n\n"

            if task["status"] in ("completed", "failed"):
                break

            await asyncio.sleep(1)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"},
    )


@router.delete("/tasks/{task_id}")
async def cancel_task(task_id: str, request: Request):
    """Cancel a running task."""
    task_store = request.app.state.task_store
    task = task_store.get(task_id)

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    task["status"] = "cancelled"
    return {"task_id": task_id, "status": "cancelled"}
