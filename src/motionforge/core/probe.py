from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from .utils import run_checked


def probe_media(path: str | Path) -> dict[str, Any]:
    path = Path(path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(path)
    result = run_checked([
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(path),
    ])
    payload = json.loads(result.stdout)
    streams = payload.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    if not video:
        raise ValueError("No video stream found")
    audio = [s for s in streams if s.get("codec_type") == "audio"]
    fps_text = video.get("avg_frame_rate") or video.get("r_frame_rate") or "0/1"
    try:
        n, d = fps_text.split("/", 1)
        fps = float(n) / float(d) if float(d) else 0.0
    except Exception:
        fps = 0.0
    duration = float(payload.get("format", {}).get("duration") or video.get("duration") or 0.0)
    return {
        "path": str(path),
        "container": payload.get("format", {}).get("format_name"),
        "duration_seconds": duration,
        "size_bytes": path.stat().st_size,
        "video": {
            "codec": video.get("codec_name"), "profile": video.get("profile"),
            "width": int(video.get("width") or 0), "height": int(video.get("height") or 0),
            "pixel_format": video.get("pix_fmt"), "fps": fps,
            "fps_raw": fps_text, "time_base": video.get("time_base"),
            "color_space": video.get("color_space"), "color_transfer": video.get("color_transfer"),
            "color_primaries": video.get("color_primaries"), "field_order": video.get("field_order"),
            "nb_frames": video.get("nb_frames"),
        },
        "audio": [
            {"codec": a.get("codec_name"), "sample_rate": int(a.get("sample_rate") or 0),
             "channels": int(a.get("channels") or 0), "channel_layout": a.get("channel_layout"),
             "bit_rate": a.get("bit_rate")} for a in audio
        ],
        "has_audio": bool(audio),
        "stream_count": len(streams),
    }
