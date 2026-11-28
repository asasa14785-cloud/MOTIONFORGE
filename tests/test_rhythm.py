from motionforge.core.rhythm import rank_edit_points


def test_rhythm_prefers_phrase_and_visual_peak_over_speech_cut():
    items = [
        {"id": "good", "time_seconds": 2.0, "semantic_cut_value": 0.8},
        {"id": "bad", "time_seconds": 2.1, "inside_speech": True, "semantic_cut_value": 1.0},
    ]
    result = rank_edit_points(items, beats=[2.0], speech_boundaries=[2.0], visual_peaks=[2.0])
    assert result[0]["id"] == "good"
    assert result[1]["alignment_score"] < result[0]["alignment_score"]
    assert result[1]["signals"]["inside_speech"] is True
    assert result[0]["decision"] == "REVIEW_CANDIDATE"
