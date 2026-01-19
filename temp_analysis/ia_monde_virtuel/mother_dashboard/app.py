
"""mother_dashboard.app
Flask entrypoint for the Kimham AI demo.
"""
from __future__ import annotations

import os
import sys
import json
import threading
import time
from typing import Dict, Any

from flask import Flask, jsonify, render_template, request

# Ensure parent is importable when run without PYTHONPATH
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(BASE_DIR, ".."))

from universe.universe import Universe  # noqa: E402
from mother_ai.engine import MotherAI  # noqa: E402

app = Flask(__name__, template_folder="templates", static_folder="static")


def load_config() -> Dict[str, Any]:
    """Load simple YAML config if present."""
    try:
        import yaml

        cfg_path = os.path.join(os.path.dirname(BASE_DIR), "configs", "config.yaml")
        if os.path.exists(cfg_path):
            with open(cfg_path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
    except Exception:
        pass
    return {}


CFG = load_config()
universe = Universe(count=int(CFG.get("app", {}).get("universe", {}).get("initial_agents", 25)))
mother = MotherAI(universe)


def background_loop(interval: float = (CFG.get("app", {}).get("universe", {}).get("step_interval_ms", 250) / 1000.0)):
    while True:
        try:
            universe.step()
        except Exception:
            # keep the loop alive
            pass
        time.sleep(max(0.05, float(interval)))


# Start background simulation
_thread = threading.Thread(target=background_loop, daemon=True)
_thread.start()


@app.route("/healthz")
def healthz():
    return jsonify({"status": "ok"})


@app.route("/")
def index():
    return render_template("index.html", app_name=CFG.get("app", {}).get("name", "Kimham AI"))


@app.route("/api/agents")
def api_agents():
    data = universe.snapshot()
    # truncate per item for the UI list
    for d in data:
        d.pop("aggressiveness", None)
        d.pop("cooperativeness", None)
        d.pop("generation", None)
    return jsonify(data)


@app.route("/api/agent/<marker>")
def api_agent(marker: str):
    a = universe.find_by_marker(marker)
    if not a:
        return jsonify({"error": "not found"}), 404
    snap = a.snapshot().__dict__
    return jsonify(snap)


@app.route("/api/modify_agent", methods=["POST"])
def api_modify_agent():
    try:
        payload = request.get_json(force=True)
        marker = payload.get("marker")
        updates = payload.get("updates", {})
        if not marker or not isinstance(updates, dict):
            return jsonify({"error": "invalid payload"}), 400
        ok = universe.modify_agent(marker, updates)
        return jsonify({"success": ok})
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route("/chat", methods=["POST"])  # small command interface
def chat():
    payload = request.get_json(force=True) or {}
    message = payload.get("message", "")
    response = mother.respond(message)
    return jsonify(response)


@app.route("/audit")
def audit():
    return jsonify({
        "projects": universe.project_status(),
        "societies": universe.society_info(),
    })


def create_app():
    return app


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 6000))
    app.run(host="0.0.0.0", port=port, debug=False)


# --- LEGACY INTEGRATION HOOKS ---
@app.post("/legacy/run")
def legacy_run():
    """
    Dynamically import and run a callable from legacy code.
    Body: {"module":"legacy.path.to.module", "callable":"main", "args": [], "kwargs": {}}
    Returns JSON with "ok": true/false.
    """
    payload = request.get_json(force=True) or {}
    modname = payload.get("module")
    callname = payload.get("callable", "main")
    args = payload.get("args", [])
    kwargs = payload.get("kwargs", {})
    if not modname:
        return jsonify({"ok": False, "error": "module missing"}), 400
    try:
        import importlib
        m = importlib.import_module(modname)
        fn = getattr(m, callname, None)
        if callable(fn):
            res = fn(*args, **kwargs)
            return jsonify({"ok": True, "result": str(res)})
        return jsonify({"ok": False, "error": f"callable {callname} not found"}), 404
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


@app.get("/legacy/list")
def legacy_list():
    import json, os
    cfg = os.path.join(os.path.dirname(os.path.dirname(__file__)), "configs", "legacy_launchers.json")
    try:
        with open(cfg, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        data = {"launchers": []}
    return jsonify(data)
