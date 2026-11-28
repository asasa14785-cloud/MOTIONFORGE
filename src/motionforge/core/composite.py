from __future__ import annotations
from pathlib import Path
from .utils import run_checked


def composite_alpha(source: str | Path, overlay: str | Path, output: str | Path, crf: int = 18, preset: str = "medium") -> Path:
    source, overlay, output = [Path(x).expanduser().resolve() for x in (source, overlay, output)]
    if not source.is_file() or not overlay.is_file():
        raise FileNotFoundError("Source video or overlay does not exist")
    output.parent.mkdir(parents=True, exist_ok=True)
    run_checked([
        "ffmpeg", "-hide_banner", "-y", "-i", str(source), "-i", str(overlay),
        "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:shortest=0:eof_action=pass:repeatlast=0[v]",
        "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", str(crf),
        "-preset", preset, "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(output),
    ], timeout=7200)
    return output
