#!/usr/bin/env python3
"""
Orchestrator State Manager — handles state persistence, resumability, and querying.
Used by the dashboard and can be used standalone for debugging.
"""

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_STATE_FILE = "orchestrator_state.json"
DEFAULT_LOG_FILE = "orchestrator_log.md"


def load_state(state_file: str = DEFAULT_STATE_FILE) -> dict | None:
    """Load the current orchestrator state from disk."""
    path = Path(state_file)
    if not path.exists():
        return None
    with open(path) as f:
        return json.load(f)


def save_state(state: dict, state_file: str = DEFAULT_STATE_FILE) -> None:
    """Persist state to disk with updated timestamp."""
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    with open(state_file, "w") as f:
        json.dump(state, f, indent=2)


def init_state(prd_file: str, tasks: list[dict]) -> dict:
    """Create a fresh state object."""
    now = datetime.now(timezone.utc).isoformat()
    return {
        "prd_file": prd_file,
        "status": "in_progress",
        "current_task": 1,
        "total_tasks": len(tasks),
        "tasks": [
            {
                "id": i + 1,
                "title": t["title"],
                "phase": t.get("phase", "Unknown"),
                "dependencies": t.get("dependencies", []),
                "status": "pending",
                "attempts": 0,
                "spec_file": None,
                "review": None,
                "error_log": [],
                "started_at": None,
                "completed_at": None,
            }
            for i, t in enumerate(tasks)
        ],
        "started_at": now,
        "updated_at": now,
        "completed_at": None,
    }


def get_next_task(state: dict) -> dict | None:
    """Return the next pending/in-progress task, or None if all done."""
    for task in state["tasks"]:
        if task["status"] not in ("completed", "failed"):
            return task
    return None


def get_progress(state: dict) -> dict:
    """Return a progress summary."""
    tasks = state["tasks"]
    completed = sum(1 for t in tasks if t["status"] == "completed")
    failed = sum(1 for t in tasks if t["status"] == "failed")
    pending = sum(1 for t in tasks if t["status"] == "pending")
    in_progress = sum(1 for t in tasks if t["status"] not in ("completed", "failed", "pending"))
    total_attempts = sum(t["attempts"] for t in tasks)

    return {
        "total": len(tasks),
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "in_progress": in_progress,
        "total_attempts": total_attempts,
        "percent_complete": round(completed / len(tasks) * 100, 1) if tasks else 0,
        "status": state["status"],
    }


def get_task_by_id(state: dict, task_id: int) -> dict | None:
    """Get a specific task by its ID."""
    for task in state["tasks"]:
        if task["id"] == task_id:
            return task
    return None


def update_task(state: dict, task_id: int, updates: dict) -> dict:
    """Update a specific task's fields."""
    for task in state["tasks"]:
        if task["id"] == task_id:
            task.update(updates)
            break
    return state


def read_log(log_file: str = DEFAULT_LOG_FILE) -> str:
    """Read the orchestrator log file."""
    path = Path(log_file)
    if not path.exists():
        return ""
    return path.read_text()


def get_specs(specs_dir: str = "specs") -> list[dict]:
    """List all spec files with metadata."""
    path = Path(specs_dir)
    if not path.exists():
        return []
    specs = []
    for f in sorted(path.glob("task_*.md")):
        specs.append({
            "filename": f.name,
            "path": str(f),
            "size": f.stat().st_size,
            "modified": datetime.fromtimestamp(f.stat().st_mtime, tz=timezone.utc).isoformat(),
        })
    return specs


# CLI interface for quick debugging
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: state_manager.py [status|progress|task <id>|log|specs]")
        sys.exit(1)

    cmd = sys.argv[1]
    state = load_state()

    if cmd == "status":
        if state:
            print(json.dumps({"status": state["status"], "current_task": state["current_task"], "total_tasks": state["total_tasks"]}, indent=2))
        else:
            print("No state file found.")

    elif cmd == "progress":
        if state:
            print(json.dumps(get_progress(state), indent=2))
        else:
            print("No state file found.")

    elif cmd == "task" and len(sys.argv) >= 3:
        if state:
            task = get_task_by_id(state, int(sys.argv[2]))
            print(json.dumps(task, indent=2) if task else "Task not found.")
        else:
            print("No state file found.")

    elif cmd == "log":
        print(read_log())

    elif cmd == "specs":
        print(json.dumps(get_specs(), indent=2))

    else:
        print(f"Unknown command: {cmd}")
