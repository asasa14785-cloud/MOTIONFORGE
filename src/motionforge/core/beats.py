from __future__ import annotations
from pathlib import Path
from typing import Any
import numpy as np


def analyze_beats(media_path: str | Path, max_seconds: float | None = None) -> dict[str, Any]:
    """Return beat/downbeat candidates with librosa; always treat them as suggestions."""
    try:
        import librosa
    except ImportError as exc:
        raise RuntimeError("Beat analysis requires librosa. Install: pip install 'motionforge[audio]' ") from exc
    y, sr = librosa.load(str(media_path), sr=22050, mono=True, duration=max_seconds)
    if y.size == 0:
        return {"tempo_bpm": None, "beats": [], "note": "No decodable audio samples."}
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    onset_env = librosa.onset.onset_strength(y=y, sr=sr)
    onset_frames = librosa.onset.onset_detect(onset_envelope=onset_env, sr=sr, units="frames")
    onset_times = librosa.frames_to_time(onset_frames, sr=sr)
    return {
        "tempo_bpm_estimate": float(np.asarray(tempo).reshape(-1)[0]),
        "beats_seconds": [round(float(t), 4) for t in beat_times],
        "onset_candidates_seconds": [round(float(t), 4) for t in onset_times],
        "note": "Beat tracking is an estimate. Do not cut through speech or action solely because a beat occurs.",
    }
