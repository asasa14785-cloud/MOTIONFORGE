from motionforge.core.timeline import validate_plan


def minimal_plan():
    return {
        "schema_version": "1.0.0",
        "project_id": "test",
        "source": {"path": "source.mp4", "sha256": "a" * 64},
        "format": {"width": 1920, "height": 1080, "fps": 24, "duration_seconds": 10},
        "tracks": [{"id": "V1", "kind": "video", "clips": [{"id": "base", "timeline_in": 0, "duration": 10}]}],
        "render_policy": {"overlay_only": True},
    }


def test_valid_plan_passes():
    assert validate_plan(minimal_plan()) == []


def test_clip_outside_duration_fails():
    plan = minimal_plan()
    plan["tracks"][0]["clips"][0]["duration"] = 11
    assert any("exceeds project duration" in x for x in validate_plan(plan))


def test_external_asset_without_license_fails():
    plan = minimal_plan()
    plan["tracks"].append({"id": "G1", "kind": "graphics", "clips": [{"id": "x", "timeline_in": 1, "duration": 2, "asset_source": "https://asset.invalid/x.png"}]})
    assert any("no approved license" in x for x in validate_plan(plan))
