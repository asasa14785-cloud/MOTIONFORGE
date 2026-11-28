from __future__ import annotations

from typing import Any

PROFILES: dict[str, dict[str, float]] = {
    "ad": {
        "semantic_relevance": 0.19, "visual_quality": 0.14, "novelty": 0.14,
        "action_completeness": 0.13, "speech_completeness": 0.08,
        "music_alignment": 0.10, "negative_space": 0.08, "hook_strength": 0.14,
    },
    "tutorial": {
        "semantic_relevance": 0.20, "visual_quality": 0.08, "novelty": 0.04,
        "action_completeness": 0.12, "speech_completeness": 0.20,
        "music_alignment": 0.03, "negative_space": 0.08, "instruction_clarity": 0.25,
    },
    "music_promo": {
        "semantic_relevance": 0.10, "visual_quality": 0.15, "novelty": 0.14,
        "action_completeness": 0.14, "speech_completeness": 0.02,
        "music_alignment": 0.25, "negative_space": 0.05, "motion_peak": 0.15,
    },
    "portfolio": {
        "semantic_relevance": 0.12, "visual_quality": 0.20, "novelty": 0.20,
        "action_completeness": 0.10, "speech_completeness": 0.03,
        "music_alignment": 0.07, "negative_space": 0.10, "craft_quality": 0.18,
    },
}

PENALTIES = {
    "technical_defect": 0.22,
    "redundancy": 0.14,
    "blur_penalty": 0.08,
    "exposure_penalty": 0.08,
    "continuity_penalty": 0.12,
}


def _unit(value: Any, field: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"Signal {field!r} must be numeric in [0, 1]") from exc
    if not 0.0 <= number <= 1.0:
        raise ValueError(f"Signal {field!r} must be in [0, 1], got {number}")
    return number


def score_shot(shot: dict[str, Any], profile: str = "ad") -> dict[str, Any]:
    """Score an already-analysed shot; perception scores must be supplied by analyzers/agent."""
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile {profile!r}; choose from {', '.join(PROFILES)}")
    signals = shot.get("signals", {})
    weights = PROFILES[profile]
    missing = [name for name in weights if name not in signals]
    if missing:
        raise ValueError(f"Shot {shot.get('shot_id', '<unknown>')} is missing profile signals: {missing}")
    components = {name: _unit(signals[name], name) * weight for name, weight in weights.items()}
    penalty_components = {name: _unit(signals.get(name, 0.0), name) * weight for name, weight in PENALTIES.items()}
    raw = sum(components.values())
    penalties = sum(penalty_components.values())
    total = max(0.0, min(1.0, raw - penalties))
    return {
        "shot_id": shot.get("shot_id"),
        "profile": profile,
        "score": round(total, 4),
        "score_100": round(total * 100, 1),
        "positive_components": {k: round(v, 4) for k, v in components.items()},
        "penalties": {k: round(v, 4) for k, v in penalty_components.items() if v},
        "missing_optional_signals": [k for k in PENALTIES if k not in signals],
        "evidence": shot.get("evidence", []),
        "human_review_required": True,
    }


def rank_shots(shots: list[dict[str, Any]], profile: str = "ad") -> list[dict[str, Any]]:
    scored = [score_shot(shot, profile) for shot in shots]
    return sorted(scored, key=lambda row: (-row["score"], str(row.get("shot_id") or "")))


def select_diverse_shots(
    shots: list[dict[str, Any]], *, profile: str = "ad", limit: int = 8,
    max_same_cluster: int = 2, similarity_penalty: float = 0.12,
) -> list[dict[str, Any]]:
    """Greedy diverse selection using caller-provided semantic/visual cluster IDs."""
    if limit < 1 or max_same_cluster < 1 or not 0 <= similarity_penalty <= 1:
        raise ValueError("Invalid selection parameters")
    ranked = rank_shots(shots, profile)
    by_id = {str(s.get("shot_id")): s for s in shots}
    selected: list[dict[str, Any]] = []
    cluster_counts: dict[str, int] = {}
    remaining = list(ranked)
    while remaining and len(selected) < limit:
        candidates = []
        for row in remaining:
            original = by_id[str(row.get("shot_id"))]
            cluster = str(original.get("cluster_id") or f"__unclustered__:{row.get('shot_id')}")
            repeated = cluster_counts.get(cluster, 0)
            diversity_adjusted = row["score"] - (similarity_penalty if repeated else 0.0)
            if repeated >= max_same_cluster:
                diversity_adjusted -= 1.0
            candidates.append((diversity_adjusted, row, cluster))
        adjusted, chosen, cluster = max(candidates, key=lambda x: (x[0], x[1]["score"], str(x[1].get("shot_id"))))
        if adjusted < 0:
            break
        chosen = {**chosen, "selection_score": round(adjusted, 4), "cluster_id": cluster,
                  "selection_reason": "Highest remaining utility after cluster-diversity penalty."}
        selected.append(chosen)
        cluster_counts[cluster] = cluster_counts.get(cluster, 0) + 1
        remaining = [r for r in remaining if r.get("shot_id") != chosen.get("shot_id")]
    return selected
