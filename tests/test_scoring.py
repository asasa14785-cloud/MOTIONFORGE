import pytest
from motionforge.core.scoring import rank_shots, select_diverse_shots, score_shot


def shot(shot_id, cluster, relevance, quality, novelty=0.7):
    return {
        "shot_id": shot_id,
        "cluster_id": cluster,
        "signals": {
            "semantic_relevance": relevance, "visual_quality": quality, "novelty": novelty,
            "action_completeness": 0.8, "speech_completeness": 0.8,
            "music_alignment": 0.7, "negative_space": 0.6, "hook_strength": 0.8,
        },
        "evidence": ["test-fixture"],
    }


def test_shot_scoring_is_normalized_and_explained():
    result = score_shot(shot("A", "x", 0.9, 0.8))
    assert 0 <= result["score"] <= 1
    assert result["score_100"] > 50
    assert result["human_review_required"] is True
    assert "positive_components" in result


def test_shot_scoring_rejects_missing_required_signals():
    with pytest.raises(ValueError):
        score_shot({"shot_id": "broken", "signals": {"semantic_relevance": 0.4}})


def test_diverse_selection_limits_repeated_clusters():
    shots = [shot("A", "same", 1, 1), shot("B", "same", .99, .98), shot("C", "other", .8, .8)]
    selected = select_diverse_shots(shots, limit=3, max_same_cluster=1)
    assert len(selected) == 2
    assert len({item["cluster_id"] for item in selected}) == 2
