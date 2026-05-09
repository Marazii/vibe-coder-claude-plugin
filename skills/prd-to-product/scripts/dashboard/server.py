#!/usr/bin/env python3
"""
Vibe Coder Dashboard — Real-time GUI for tracking the orchestrator build process.
Run: python server.py [--port 8420] [--project-dir /path/to/project]
"""

import argparse
import json
import os
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

# Add parent dir so we can import state_manager
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from state_manager import load_state, get_progress, read_log, get_specs

PROJECT_DIR = os.getcwd()
DASHBOARD_DIR = Path(__file__).resolve().parent


class DashboardHandler(SimpleHTTPRequestHandler):
    """Serves the dashboard UI and provides API endpoints for live data."""

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        # API Routes
        if path == "/api/state":
            self._json_response(self._get_state())
        elif path == "/api/progress":
            self._json_response(self._get_progress())
        elif path == "/api/log":
            self._json_response({"log": self._get_log()})
        elif path == "/api/specs":
            self._json_response({"specs": self._get_specs()})
        elif path == "/api/task":
            params = parse_qs(parsed.query)
            task_id = int(params.get("id", [0])[0])
            self._json_response(self._get_task(task_id))
        elif path == "/api/spec-content":
            params = parse_qs(parsed.query)
            filename = params.get("file", [""])[0]
            self._json_response({"content": self._read_spec(filename)})
        elif path == "/api/files":
            self._json_response({"files": self._get_project_files()})
        elif path == "/" or path == "/index.html":
            self._serve_file("templates/index.html", "text/html")
        elif path.startswith("/static/"):
            rel_path = path[1:]  # Remove leading /
            content_types = {
                ".css": "text/css",
                ".js": "application/javascript",
                ".svg": "image/svg+xml",
                ".png": "image/png",
                ".ico": "image/x-icon",
            }
            ext = Path(path).suffix
            ct = content_types.get(ext, "application/octet-stream")
            self._serve_file(rel_path, ct)
        else:
            self.send_error(404)

    def _get_state(self) -> dict:
        state = load_state(os.path.join(PROJECT_DIR, "orchestrator_state.json"))
        return state if state else {"status": "no_state", "message": "No build in progress. Run the prd-to-product skill to start."}

    def _get_progress(self) -> dict:
        state = load_state(os.path.join(PROJECT_DIR, "orchestrator_state.json"))
        if not state:
            return {"status": "no_state"}
        return get_progress(state)

    def _get_log(self) -> str:
        return read_log(os.path.join(PROJECT_DIR, "orchestrator_log.md"))

    def _get_specs(self) -> list:
        return get_specs(os.path.join(PROJECT_DIR, "specs"))

    def _get_task(self, task_id: int) -> dict:
        state = load_state(os.path.join(PROJECT_DIR, "orchestrator_state.json"))
        if not state:
            return {"error": "No state file found"}
        for task in state["tasks"]:
            if task["id"] == task_id:
                return task
        return {"error": f"Task {task_id} not found"}

    def _read_spec(self, filename: str) -> str:
        if not filename or ".." in filename:
            return "Invalid filename"
        spec_path = Path(PROJECT_DIR) / "specs" / filename
        if spec_path.exists():
            return spec_path.read_text()
        return f"Spec file not found: {filename}"

    def _get_project_files(self) -> list:
        """List files created/modified by the build (non-orchestrator files)."""
        ignore = {"orchestrator_state.json", "orchestrator_log.md", "orchestrator_plan.md", "prd.md", "specs", ".git", "node_modules", "__pycache__", ".next", "dist", "build"}
        files = []
        project_path = Path(PROJECT_DIR)
        for item in sorted(project_path.rglob("*")):
            if item.is_file():
                rel = item.relative_to(project_path)
                parts = rel.parts
                if any(p in ignore or p.startswith(".") for p in parts):
                    continue
                files.append({
                    "path": str(rel),
                    "size": item.stat().st_size,
                    "modified": datetime.fromtimestamp(item.stat().st_mtime, tz=timezone.utc).isoformat(),
                })
        return files[:200]  # Cap at 200 files

    def _json_response(self, data: dict | list):
        body = json.dumps(data, indent=2, default=str).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def _serve_file(self, rel_path: str, content_type: str):
        file_path = DASHBOARD_DIR / rel_path
        if not file_path.exists():
            self.send_error(404, f"File not found: {rel_path}")
            return
        body = file_path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        """Suppress default request logging for cleaner output."""
        pass


def main():
    parser = argparse.ArgumentParser(description="Vibe Coder Dashboard")
    parser.add_argument("--port", type=int, default=8420, help="Port to serve on (default: 8420)")
    parser.add_argument("--project-dir", type=str, default=os.getcwd(), help="Project directory to monitor")
    args = parser.parse_args()

    global PROJECT_DIR
    PROJECT_DIR = os.path.abspath(args.project_dir)

    server = HTTPServer(("0.0.0.0", args.port), DashboardHandler)
    print(f"""
╔══════════════════════════════════════════════╗
║          🎨 Vibe Coder Dashboard             ║
╠══════════════════════════════════════════════╣
║  URL:  http://localhost:{args.port}              ║
║  Project: {PROJECT_DIR[:35]:<35s}║
║  Press Ctrl+C to stop                        ║
╚══════════════════════════════════════════════╝
    """)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nDashboard stopped.")
        server.server_close()


if __name__ == "__main__":
    main()
