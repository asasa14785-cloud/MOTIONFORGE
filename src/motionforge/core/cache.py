from __future__ import annotations
from pathlib import Path
from typing import Any
from .utils import read_json, stable_hash, write_json


class DependencyCache:
    """Content-addressed node cache index for selective render invalidation.

    This is an orchestration cache manifest, not a renderer cache implementation.
    Render tools must store their own artifact and frame-range metadata.
    """
    def __init__(self, project_root: str | Path):
        self.root = Path(project_root).resolve() / "cache"
        self.root.mkdir(parents=True, exist_ok=True)
        self.path = self.root / "dependency_cache.json"
        self.data = read_json(self.path) if self.path.exists() else {"nodes": {}}

    @staticmethod
    def _validate_graph(graph: dict[str, dict[str, Any]]) -> None:
        for node_id, spec in graph.items():
            for dep in spec.get("depends_on", []):
                if dep not in graph:
                    raise ValueError(f"Node {node_id} depends on missing node {dep}")
        visiting: set[str] = set()
        visited: set[str] = set()
        def visit(node: str) -> None:
            if node in visiting:
                raise ValueError(f"Dependency cycle detected at {node}")
            if node in visited:
                return
            visiting.add(node)
            for dep in graph[node].get("depends_on", []):
                visit(dep)
            visiting.remove(node)
            visited.add(node)
        for node in graph:
            visit(node)

    def fingerprint(self, node_id: str, spec: dict[str, Any]) -> str:
        return stable_hash({
            "node": node_id,
            "inputs": spec.get("inputs", {}),
            "depends_on": sorted(spec.get("depends_on", [])),
            "time_range": spec.get("time_range"),
        })

    def update(self, graph: dict[str, dict[str, Any]]) -> dict[str, list[str]]:
        self._validate_graph(graph)
        old = self.data.get("nodes", {})
        new: dict[str, Any] = {}
        invalid: set[str] = set()
        changed: list[str] = []
        for node_id, spec in graph.items():
            fp = self.fingerprint(node_id, spec)
            new[node_id] = {
                "fingerprint": fp,
                "depends_on": spec.get("depends_on", []),
                "artifact": spec.get("artifact"),
                "time_range": spec.get("time_range"),
            }
            if node_id not in old or old[node_id].get("fingerprint") != fp:
                changed.append(node_id)
                invalid.add(node_id)
        progress = True
        while progress:
            progress = False
            for node_id, spec in new.items():
                if node_id in invalid:
                    continue
                if any(dep in invalid for dep in spec["depends_on"]):
                    invalid.add(node_id)
                    progress = True
        removed = set(old) - set(new)
        self.data = {"nodes": new}
        write_json(self.path, self.data)
        return {
            "changed": sorted(changed),
            "invalidated": sorted(invalid | removed),
            "reusable": sorted(set(new) - invalid),
            "removed": sorted(removed),
        }
