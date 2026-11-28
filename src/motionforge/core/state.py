from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from .utils import read_json, write_json

WORKFLOW_VERSION = "1.0.0"
INITIAL_STATE = "INGESTED"
ALLOWED = {
    "INGESTED": {"ANALYZED"},
    "ANALYZED": {"BRIEFED"},
    "BRIEFED": {"DIRECTION_SELECTED"},
    "DIRECTION_SELECTED": {"EDIT_PLANNED"},
    "EDIT_PLANNED": {"ASSETS_READY"},
    "ASSETS_READY": {"MOTION_BUILT"},
    "MOTION_BUILT": {"AUDIO_POSTED"},
    "AUDIO_POSTED": {"COLOR_FINISHED"},
    "COLOR_FINISHED": {"PREVIEW_RENDERED"},
    "PREVIEW_RENDERED": {"QC_REVIEW"},
    "QC_REVIEW": {"REVISION", "APPROVED"},
    "REVISION": {"PREVIEW_RENDERED"},
    "APPROVED": {"MASTER_RENDERED"},
    "MASTER_RENDERED": {"DELIVERED"},
    "DELIVERED": set(),
}


def state_path(project_root: str | Path) -> Path:
    return Path(project_root).expanduser().resolve() / "workflow_state.json"


def create_workflow_state(project_root: str | Path, project_id: str | None = None) -> dict[str, Any]:
    path = state_path(project_root)
    if path.exists():
        return read_json(path)
    now = datetime.now(timezone.utc).isoformat()
    state = {
        "schema_version": WORKFLOW_VERSION,
        "project_id": project_id or Path(project_root).name,
        "state": INITIAL_STATE,
        "created_at": now,
        "updated_at": now,
        "events": [{"from": None, "to": INITIAL_STATE, "at": now, "actor": "motionforge", "note": "Project ingested; source is read-only."}],
    }
    write_json(path, state)
    return state


def transition_workflow(
    project_root: str | Path, target: str, *, actor: str = "agent", note: str = "",
    qc_critical_count: int | None = None, rights_commercial_ready: bool | None = None,
) -> dict[str, Any]:
    path = state_path(project_root)
    if not path.exists():
        raise FileNotFoundError(f"Workflow state not found: {path}. Create a project first.")
    data = read_json(path)
    current = data.get("state")
    target = target.upper()
    if target not in ALLOWED.get(current, set()):
        raise ValueError(f"Illegal workflow transition: {current} -> {target}")
    if target == "ASSETS_READY" and rights_commercial_ready is not True:
        raise ValueError("Cannot enter ASSETS_READY: pass rights_commercial_ready=True after a completed rights check.")
    if target == "APPROVED" and qc_critical_count is None:
        raise ValueError("QC_REVIEW -> APPROVED requires qc_critical_count from a completed QC report.")
    if target == "APPROVED" and qc_critical_count > 0:
        raise ValueError("Cannot approve while critical QC defects remain.")
    now = datetime.now(timezone.utc).isoformat()
    data["state"] = target
    data["updated_at"] = now
    data.setdefault("events", []).append({
        "from": current, "to": target, "at": now, "actor": actor, "note": note,
        "qc_critical_count": qc_critical_count, "rights_commercial_ready": rights_commercial_ready,
    })
    write_json(path, data)
    return data
