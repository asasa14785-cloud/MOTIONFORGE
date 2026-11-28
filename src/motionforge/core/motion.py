from __future__ import annotations
import tempfile
from pathlib import Path
from typing import Any
from .utils import run_checked


def analyze_global_motion(video: str | Path, sample_interval: float = 0.5, max_width: int = 640) -> dict[str, Any]:
    """Estimate frame-to-frame global optical-flow magnitude using optional OpenCV.

    This is a scene-level motion signal, not object tracking or camera-motion compensation.
    """
    try:
        import cv2
        import numpy as np
    except ImportError as exc:
        raise RuntimeError("Motion analysis requires OpenCV and NumPy. Install: pip install 'motionforge[vision]'") from exc
    video = Path(video).expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    if sample_interval <= 0:
        raise ValueError("sample_interval must be positive")
    with tempfile.TemporaryDirectory(prefix="motionforge-flow-") as td:
        pattern = str(Path(td) / "f_%05d.jpg")
        run_checked([
            "ffmpeg", "-hide_banner", "-y", "-i", str(video), "-vf",
            f"fps=1/{sample_interval:.4f},scale='min({max_width},iw)':-2", "-q:v", "4", pattern,
        ], timeout=3600)
        frames = sorted(Path(td).glob("f_*.jpg"))
        if len(frames) < 2:
            return {"samples": len(frames), "pairs": [], "overall": None, "note": "Need at least two sampled frames."}
        prev = cv2.imread(str(frames[0]), cv2.IMREAD_GRAYSCALE)
        pairs = []
        for i, frame_path in enumerate(frames[1:], start=1):
            curr = cv2.imread(str(frame_path), cv2.IMREAD_GRAYSCALE)
            if prev is None or curr is None:
                continue
            flow = cv2.calcOpticalFlowFarneback(prev, curr, None, 0.5, 3, 15, 3, 5, 1.2, 0)
            magnitude, _ = cv2.cartToPolar(flow[..., 0], flow[..., 1])
            pairs.append({
                "sample_time_seconds": round(i * sample_interval, 3),
                "mean_flow_px": round(float(np.mean(magnitude)), 4),
                "p95_flow_px": round(float(np.percentile(magnitude, 95)), 4),
                "high_motion_fraction": round(float(np.mean(magnitude > 3.0)), 4),
            })
            prev = curr
        vals = [p["mean_flow_px"] for p in pairs]
        return {
            "method": "opencv-farneback-global-flow",
            "samples": len(frames), "pairs": pairs,
            "overall": {"mean_flow_px": round(float(np.mean(vals)), 4), "max_flow_px": round(float(np.max(vals)), 4)} if vals else None,
            "limitations": ["Global frame-to-frame motion only; camera movement and subject movement are mixed.", "Not a substitute for object tracking, stabilization, or semantic action recognition."],
        }
