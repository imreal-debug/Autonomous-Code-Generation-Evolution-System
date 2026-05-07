import os
from pathlib import Path


def write_file(workspace_path: str, relative_path: str, content: str) -> dict:
    """Write content to a file in the workspace with path validation."""
    if ".." in relative_path or os.path.isabs(relative_path):
        raise ValueError(f"Invalid path: {relative_path}")

    full_path = Path(workspace_path) / relative_path
    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")

    return {
        "success": True,
        "path": str(full_path),
        "size": len(content.encode("utf-8")),
    }
