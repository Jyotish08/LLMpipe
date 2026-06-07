import json
import os
from typing import Dict, List, Tuple

MEMORY_FILE = "memory/tool_reliability.json"


def _load() -> Dict[str, Dict[str, int]]:

    os.makedirs("memory", exist_ok=True)

    if not os.path.exists(MEMORY_FILE):
        return {}

    with open(MEMORY_FILE, "r") as handle:
        try:
            return json.load(handle)
        except Exception:
            return {}


def _save(data: Dict[str, Dict[str, int]]) -> None:

    os.makedirs("memory", exist_ok=True)

    with open(MEMORY_FILE, "w") as handle:
        json.dump(data, handle, indent=2)


def _init_tool(data: Dict[str, Dict[str, int]], tool: str) -> None:

    if tool not in data:
        data[tool] = {"success": 0, "failure": 0}


def record_success(tool: str) -> None:

    data = _load()
    _init_tool(data, tool)
    data[tool]["success"] += 1
    _save(data)


def record_failure(tool: str) -> None:

    data = _load()
    _init_tool(data, tool)
    data[tool]["failure"] += 1
    _save(data)


def tool_score(tool: str) -> float:

    data = _load()
    stats = data.get(tool, {"success": 0, "failure": 0})
    total = stats["success"] + stats["failure"]
    if total == 0:
        return 0.0
    return (stats["success"] / total) - (stats["failure"] / total)


def rank_tools(tools: List[str]) -> List[str]:

    scored: List[Tuple[str, float]] = [
        (tool, tool_score(tool))
        for tool in tools
    ]
    scored_sorted = sorted(
        scored,
        key=lambda item: item[1],
        reverse=True
    )
    return [tool for tool, _ in scored_sorted]


def should_avoid(tool: str, threshold: int = 2) -> bool:

    data = _load()
    stats = data.get(tool, {"success": 0, "failure": 0})
    return stats["failure"] >= threshold
