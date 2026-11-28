import json
from pathlib import Path
from motionforge.core.hyperframes import generate_hyperframes_project


def test_overlay_project_uses_transparent_canvas_and_local_pinned_dependencies(tmp_path):
    plan = {
        "schema_version": "1.0.0",
        "format": {"width": 1280, "height": 720, "fps": 24, "duration_seconds": 8},
        "tracks": [{"id": "G1", "kind": "graphics", "clips": [{"id": "title", "timeline_in": 1, "duration": 3, "text": "HELLO", "enter": "slam"}]}],
    }
    plan_path = tmp_path / "plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    out = generate_hyperframes_project(plan_path, tmp_path / "overlay")
    page = (out / "index.html").read_text(encoding="utf-8")
    package = json.loads((out / "package.json").read_text())
    assert "background:transparent" in page
    assert "visibility:hidden" not in page
    assert "window.__timelines.main=tl" in page
    assert package["dependencies"]["hyperframes"] == "0.9.104"
    assert package["dependencies"]["gsap"] == "3.12.5"


def test_empty_graphics_track_produces_blank_transparent_overlay(tmp_path):
    plan = {
        "schema_version": "1.0.0",
        "format": {"width": 640, "height": 360, "fps": 24, "duration_seconds": 5},
        "tracks": [{"id": "G1", "kind": "graphics", "clips": []}],
    }
    plan_path = tmp_path / "blank-plan.json"
    plan_path.write_text(json.dumps(plan), encoding="utf-8")
    out = generate_hyperframes_project(plan_path, tmp_path / "blank-overlay")
    page = (out / "index.html").read_text(encoding="utf-8")
    assert "YOUR STORY" not in page
    assert "<section" not in page
    assert 'data-duration="5.0000"' in page
    assert "background:transparent" in page
