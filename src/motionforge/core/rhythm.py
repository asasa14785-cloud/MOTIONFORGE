from __future__ import annotations

from typing import Any


def _nearest_distance(time_value: float, marks: list[float]) -> float | None:
    return min((abs(time_value - mark) for mark in marks), default=None)


def rank_edit_points(
    candidates: list[dict[str, Any]], *, beats: list[float] | None = None,
    speech_boundaries: list[float] | None = None, visual_peaks: list[float] | None = None,
    radius_seconds: float = 0.35,
) -> list[dict[str, Any]]:
    """Rank candidate edit points by beat, phrase and visual-action evidence.

    This does not decide cuts automatically. A high score can still be invalid if it
    cuts a word, breaks continuity, or damages narrative meaning.
    """
    if radius_seconds <= 0:
        raise ValueError("radius_seconds must be > 0")
    beats = sorted(float(x) for x in (beats or []))
    speech_boundaries = sorted(float(x) for x in (speech_boundaries or []))
    visual_peaks = sorted(float(x) for x in (visual_peaks or []))
    ranked = []
    for item in candidates:
        t = float(item["time_seconds"])
        beat_d = _nearest_distance(t, beats)
        speech_d = _nearest_distance(t, speech_boundaries)
        peak_d = _nearest_distance(t, visual_peaks)
        beat_score = max(0.0, 1.0 - beat_d / radius_seconds) if beat_d is not None else 0.0
        phrase_score = max(0.0, 1.0 - speech_d / radius_seconds) if speech_d is not None else 0.0
        peak_score = max(0.0, 1.0 - peak_d / radius_seconds) if peak_d is not None else 0.0
        in_speech = bool(item.get("inside_speech", False))
        continuity_penalty = min(1.0, max(0.0, float(item.get("continuity_risk", 0.0))))
        # Phrase boundary + visual event dominate pure beat proximity.
        score = 0.22 * beat_score + 0.34 * phrase_score + 0.34 * peak_score
        score += 0.10 * max(0.0, min(1.0, float(item.get("semantic_cut_value", 0.0))))
        if in_speech:
            score -= 0.45
        score -= 0.20 * continuity_penalty
        ranked.append({
            **item, "time_seconds": round(t, 4), "alignment_score": round(max(0.0, min(1.0, score)), 4),
            "signals": {"beat_distance": beat_d, "speech_boundary_distance": speech_d,
                        "visual_peak_distance": peak_d, "inside_speech": in_speech,
                        "continuity_risk": continuity_penalty},
            "decision": "REVIEW_CANDIDATE",
        })
    return sorted(ranked, key=lambda row: (-row["alignment_score"], row["time_seconds"]))
