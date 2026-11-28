from __future__ import annotations
import re
from pathlib import Path
from typing import Any
import subprocess
from .utils import run_checked

SILENCE_START = re.compile(r"silence_start: ([0-9.]+)")
SILENCE_END = re.compile(r"silence_end: ([0-9.]+) \| silence_duration: ([0-9.]+)")
MEAN_VOL = re.compile(r"mean_volume: ([-0-9.]+) dB")
MAX_VOL = re.compile(r"max_volume: ([-0-9.]+) dB")


def analyze_audio(video: str | Path, has_audio: bool = True) -> dict[str, Any]:
    video = Path(video).expanduser().resolve()
    if not has_audio:
        return {"has_audio": False, "silence_regions": [], "note": "No audio stream detected."}
    proc = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(video),
        "-af", "silencedetect=noise=-42dB:d=0.35,volumedetect",
        "-vn", "-f", "null", "-", "-loglevel", "info",
    ], text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3600)
    log = proc.stderr
    silence_regions = []
    pending = None
    for line in log.splitlines():
        m = SILENCE_START.search(line)
        if m:
            pending = float(m.group(1))
        m = SILENCE_END.search(line)
        if m:
            end = float(m.group(1)); dur = float(m.group(2))
            silence_regions.append({"start": pending if pending is not None else max(0.0, end-dur), "end": end, "duration": dur})
            pending = None
    if pending is not None:
        silence_regions.append({"start": pending, "end": None, "duration": None})
    mean_m = MEAN_VOL.search(log); max_m = MAX_VOL.search(log)
    return {
        "has_audio": True,
        "silence_threshold_db": -42,
        "minimum_silence_seconds": 0.35,
        "silence_regions": silence_regions,
        "mean_volume_db": float(mean_m.group(1)) if mean_m else None,
        "max_volume_db": float(max_m.group(1)) if max_m else None,
        "limitations": ["Volume statistics are not integrated loudness (LUFS).", "Speech pauses must be checked against waveform and words before cutting."],
    }
