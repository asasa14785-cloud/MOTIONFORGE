from __future__ import annotations
import re
import subprocess
from pathlib import Path
from typing import Any

PTS_RE = re.compile(r"pts_time:([0-9]+(?:\.[0-9]+)?)")


def detect_candidate_changes(video: str | Path, threshold: float = 0.28) -> list[dict[str, Any]]:
    """Return FFmpeg scene-score change candidates; these are not editorial cuts."""
    if not 0.0 < threshold < 1.0:
        raise ValueError("threshold must be between 0 and 1")
    video = Path(video).expanduser().resolve()
    if not video.is_file():
        raise FileNotFoundError(video)
    command = [
        "ffmpeg", "-hide_banner", "-loglevel", "info", "-i", str(video),
        "-vf", f"select='gt(scene,{threshold})',showinfo", "-an", "-f", "null", "-",
    ]
    proc = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3600)
    # FFmpeg's null muxer may use a non-zero code on some builds even after useful analysis.
    if not PTS_RE.search(proc.stderr) and proc.returncode != 0:
        raise RuntimeError(f"FFmpeg scene analysis failed: {proc.stderr[-1600:]}")
    found: list[dict[str, Any]] = []
    last = -1.0
    for match in PTS_RE.finditer(proc.stderr):
        timestamp = float(match.group(1))
        if timestamp - last > 0.001:
            found.append({"time_seconds": round(timestamp, 4), "kind": "visual_change_candidate", "score": None})
            last = timestamp
    return found
