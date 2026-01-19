
"""mother_ai.engine
A tiny "command" interface that acts on Universe.
"""
from __future__ import annotations

from typing import Dict, Any
import re


class MotherAI:
    def __init__(self, universe):
        self.universe = universe

    def respond(self, query: str) -> Dict[str, Any]:
        q = (query or "").strip().lower()

        if q.startswith("list agents"):
            data = [s for s in self.universe.snapshot()][:50]
            return {"reply": f"{len(data)} agents (showing up to 50)", "data": data}

        m = re.match(r"show agent\s+([\w_\-]+)", q)
        if m:
            marker = m.group(1)
            a = self.universe.find_by_marker(marker)
            return (
                {"reply": "found", "data": a.snapshot().__dict__}
                if a
                else {"reply": "agent not found"}
            )

        m = re.match(r"modify agent\s+([\w_\-]+)\s+(\w+)=([\d\.]+)", q)
        if m:
            marker, field, value = m.group(1), m.group(2), float(m.group(3))
            ok = self.universe.modify_agent(marker, {field: value})
            return {"reply": "modified" if ok else "failed", "target": marker, "field": field, "value": value}

        if q.startswith("list societies"):
            return {"reply": "societies", "data": self.universe.society_info()}

        if q.startswith("list projects"):
            return {"reply": "projects", "data": self.universe.project_status()}

        return {"reply": "unknown command"}
