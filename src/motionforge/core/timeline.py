from __future__ import annotations
from pathlib import Path
from typing import Any
from .utils import read_json, write_json

PLAN_SCHEMA_VERSION = "1.0.0"


def create_starter_plan(project_root: str | Path, style: str = "editorial-premium") -> dict[str, Any]:
    root = Path(project_root).expanduser().resolve()
    project = read_json(root / "project.json")
    analysis_dir = root / "analysis"
    scenes_path = analysis_dir / "scene_candidates.json"
    scenes = read_json(scenes_path).get("candidates", []) if scenes_path.exists() else []
    duration = float(project["media"]["duration_seconds"])
    # These are editorial candidate markers, not approved cuts.
    markers = [{"time": 0.0, "kind": "start"}] + [{"time": x["time_seconds"], "kind": "candidate_change"} for x in scenes] + [{"time": duration, "kind": "end"}]
    plan = {
        "schema_version": PLAN_SCHEMA_VERSION,
        "project_id": project["project_id"],
        "source": {"path": project["source"]["path"], "sha256": project["source"]["sha256"]},
        "format": {
            "width": project["media"]["video"]["width"], "height": project["media"]["video"]["height"],
            "fps": project["media"]["video"]["fps"], "duration_seconds": duration,
        },
        "creative_direction": {
            "style": style,
            "brief": "Agent must inspect the real frames and audio before selecting edits or graphics.",
            "human_content_policy": "Do not synthesize or insert people/mascots unless explicitly requested. Preserve people already present in user footage unless instructed otherwise.",
            "principles": ["meaning before effects", "one visual priority per beat", "cut on action or audio when justified", "use negative space", "keep motion readable"],
        },
        "tracks": [
            {"id": "V1", "kind": "video", "role": "base_footage", "source": project["source"]["path"], "read_only": True, "clips": [{"id": "base-001", "source_in": 0.0, "timeline_in": 0.0, "duration": duration}]},
            {"id": "G1", "kind": "graphics", "role": "motion_overlay", "alpha": True, "clips": []},
            {"id": "S1", "kind": "sound_effects", "role": "sound_design", "clips": []},
            {"id": "M1", "kind": "music", "role": "music_bed", "clips": []},
        ],
        "candidate_markers": markers,
        "render_policy": {"overlay_only": True, "cache_policy": "content-addressed-dependency-graph", "final_composite": "single-master-encode", "smart_render": "experimental-only"},
        "approval": {"director_reviewed": False, "edit_plan_approved": False, "license_review_passed": False},
        "quality_gates": ["source_integrity", "edit_continuity", "audio_sync", "overlay_alignment", "alpha_edges", "caption_legibility", "color_consistency", "license_provenance"],
    }
    out = root / "plans" / "edit_plan.json"
    write_json(out, plan)
    return plan


def validate_plan(plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if plan.get("schema_version") != PLAN_SCHEMA_VERSION:
        errors.append("Unsupported or missing schema_version")
    fmt = plan.get("format", {})
    duration = float(fmt.get("duration_seconds") or 0)
    if duration <= 0:
        errors.append("format.duration_seconds must be > 0")
    if int(fmt.get("width") or 0) <= 0 or int(fmt.get("height") or 0) <= 0:
        errors.append("format.width/height must be > 0")
    if float(fmt.get("fps") or 0) <= 0:
        errors.append("format.fps must be > 0")
    ids = set()
    for track in plan.get("tracks", []):
        tid = track.get("id")
        if not tid or tid in ids:
            errors.append(f"Duplicate or missing track id: {tid}")
        ids.add(tid)
        for clip in track.get("clips", []):
            start = float(clip.get("timeline_in", 0))
            length = float(clip.get("duration", 0))
            if start < 0 or length <= 0:
                errors.append(f"Invalid timing in clip {clip.get('id')}")
            if start + length > duration + 0.05:
                errors.append(f"Clip {clip.get('id')} exceeds project duration")
            if track.get("kind") in {"graphics", "sound_effects", "music"}:
                license_state = clip.get("license_status")
                asset_url = clip.get("asset_source")
                if asset_url and license_state not in {"approved", "user_owned", "public_domain"}:
                    errors.append(f"Asset {clip.get('id')} has no approved license state")
    return errors


def load_and_validate(path: str | Path) -> tuple[dict[str, Any], list[str]]:
    plan = read_json(path)
    return plan, validate_plan(plan)


def assign_clip_lanes(clips: list[dict[str, Any]]) -> list[list[dict[str, Any]]]:
    """Pack overlapping clips onto separate sequential lanes (greedy interval partitioning).

    This preserves simultaneous overlay clips when exporting to serial OTIO tracks.
    Lanes are ordered by first appearance; each lane has no temporal overlaps.
    """
    ordered = sorted(clips, key=lambda c: (float(c.get("timeline_in", 0)), float(c.get("duration", 0)), str(c.get("id", ""))))
    lanes: list[list[dict[str, Any]]] = []
    lane_ends: list[float] = []
    for clip in ordered:
        start = float(clip.get("timeline_in", 0))
        duration = float(clip.get("duration", 0))
        if start < 0 or duration <= 0:
            raise ValueError(f"Invalid clip timing for lane assignment: {clip.get('id')}")
        lane_index = next((i for i, end in enumerate(lane_ends) if end <= start + 1e-9), None)
        if lane_index is None:
            lane_index = len(lanes)
            lanes.append([])
            lane_ends.append(0.0)
        lanes[lane_index].append(clip)
        lane_ends[lane_index] = start + duration
    return lanes
