#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python3}"
command -v "$PYTHON_BIN" >/dev/null 2>&1 || { echo "Python 3.11+ not found" >&2; exit 2; }
"$PYTHON_BIN" - <<'PY'
import sys
if sys.version_info < (3,11):
    raise SystemExit("Python 3.11+ required")
PY
if ! command -v ffmpeg >/dev/null 2>&1 || ! command -v ffprobe >/dev/null 2>&1; then
  echo "FFmpeg/FFprobe are required. Install them with your OS package manager first." >&2
  exit 2
fi
cd "$ROOT"
"$PYTHON_BIN" -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e '.[mcp,scene,otio,vision,audio,research,quality]'
python -m motionforge.cli doctor
printf '\nMOTIONFORGE installed. Next: read SYSTEM_PROMPT_AR.md and connect the optional MCP server.\n'
