import json
import shutil
from pathlib import Path
from datetime import datetime


def create_workspace(task_id: str, root: str = "workspace") -> str:
    """Create a workspace directory for a task."""
    ws_path = Path(root) / task_id
    ws_path.mkdir(parents=True, exist_ok=True)
    (ws_path / "backend").mkdir(exist_ok=True)
    (ws_path / "frontend").mkdir(exist_ok=True)
    return str(ws_path)


def list_workspace_files(task_id: str, root: str = "workspace") -> list[dict]:
    """List all files in a workspace with metadata."""
    ws_path = Path(root) / task_id
    files = []
    for p in ws_path.rglob("*"):
        if p.is_file():
            stat = p.stat()
            files.append({
                "path": str(p.relative_to(ws_path)),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            })
    return files


def read_workspace_file(task_id: str, relative_path: str, root: str = "workspace") -> str:
    """Read a file from the workspace."""
    file_path = Path(root) / task_id / relative_path
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {relative_path}")
    return file_path.read_text(encoding="utf-8")


def cleanup_workspace(task_id: str, root: str = "workspace") -> bool:
    """Clean up a workspace directory."""
    ws_path = Path(root) / task_id
    if ws_path.exists():
        shutil.rmtree(ws_path)
        return True
    return False


def save_state(task_id: str, state: dict, root: str = "workspace") -> None:
    """Save task state to workspace."""
    ws_path = Path(root) / task_id
    ws_path.mkdir(parents=True, exist_ok=True)
    state_path = ws_path / "state.json"
    state_path.write_text(json.dumps(state, indent=2, default=str), encoding="utf-8")


def load_state(task_id: str, root: str = "workspace") -> dict | None:
    """Load task state from workspace."""
    state_path = Path(root) / task_id / "state.json"
    if state_path.exists():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return None
