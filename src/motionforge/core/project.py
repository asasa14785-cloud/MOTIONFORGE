from __future__ import annotations
from pathlib import Path
from datetime import datetime, timezone
from typing import Any
from .probe import probe_media
from .utils import sha256_file, write_json
from .state import create_workflow_state

PROJECT_DIRS = ["analysis", "plans", "assets", "renders/overlays", "renders/previews", "renders/final", "cache", "logs", "research"]


def create_project(source: str | Path, output_dir: str | Path) -> dict[str, Any]:
    source = Path(source).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    output_dir = Path(output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    for rel in PROJECT_DIRS:
        (output_dir / rel).mkdir(parents=True, exist_ok=True)
    media = probe_media(source)
    project = {
        "schema_version": "1.0.0",
        "project_id": output_dir.name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "path": str(source), "sha256": sha256_file(source),
            "immutable": True, "copy_into_project": False,
        },
        "media": media,
        "project_root": str(output_dir),
        "editing_policy": {"never_overwrite_source": True, "render_overlays_separately": True, "human_review_before_final": True},
    }
    write_json(output_dir / "project.json", project)
    create_workflow_state(output_dir, output_dir.name)
    return project
