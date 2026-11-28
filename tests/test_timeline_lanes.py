import pytest
from motionforge.core.timeline import assign_clip_lanes


def test_overlapping_graphics_are_assigned_to_separate_otio_lanes():
    clips = [
        {"id": "A", "timeline_in": 1.0, "duration": 3.0},
        {"id": "B", "timeline_in": 2.0, "duration": 2.0},
        {"id": "C", "timeline_in": 4.0, "duration": 1.0},
    ]
    lanes = assign_clip_lanes(clips)
    assert [[c["id"] for c in lane] for lane in lanes] == [["A", "C"], ["B"]]


def test_clip_can_start_when_previous_lane_clip_ends():
    lanes = assign_clip_lanes([
        {"id": "A", "timeline_in": 0, "duration": 2},
        {"id": "B", "timeline_in": 2, "duration": 1},
    ])
    assert len(lanes) == 1


def test_lane_assignment_rejects_invalid_clip_time():
    with pytest.raises(ValueError):
        assign_clip_lanes([{"id": "bad", "timeline_in": -1, "duration": 2}])
