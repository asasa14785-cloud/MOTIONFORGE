from __future__ import annotations
import shutil
from pathlib import Path
from typing import Any
from .utils import run_checked


def transcribe_with_whisperx(media_path: str | Path, output_dir: str | Path, model: str = "large-v3", language: str | None = None) -> dict[str, Any]:
    """Invoke an installed WhisperX CLI; model and diarization terms must be checked separately."""
    executable = shutil.which("whisperx")
    if not executable:
        raise RuntimeError("WhisperX CLI not found. Install it in an isolated environment; see docs/PIPELINE_AR.md")
    source = Path(media_path).expanduser().resolve()
    out = Path(output_dir).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(source)
    out.mkdir(parents=True, exist_ok=True)
    cmd = [executable, str(source), "--model", model, "--output_dir", str(out), "--output_format", "json"]
    if language:
        cmd.extend(["--language", language])
    proc = run_checked(cmd, timeout=24 * 3600)
    json_files = sorted(out.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not json_files:
        raise RuntimeError(f"WhisperX completed but no JSON transcript was produced. stdout={proc.stdout[-1000:]} stderr={proc.stderr[-1000:]}")
    return {"transcript_json": str(json_files[0]), "model": model, "language": language, "stdout_tail": proc.stdout[-1000:]}
