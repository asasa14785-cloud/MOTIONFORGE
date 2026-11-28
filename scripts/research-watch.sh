#!/usr/bin/env bash
set -euo pipefail
QUERY="${1:-agentic video editing motion graphics tracking audio}"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
OUT="${MOTIONFORGE_RESEARCH_OUT:-research/snapshots/$STAMP}"
mkdir -p "$OUT"
motionforge research all "$QUERY" --limit 12 --out "$OUT/all_sources.json"
motionforge research arxiv "$QUERY" --limit 15 --out "$OUT/arxiv.json"
motionforge research patents "$QUERY" --topic agentic_video_editing --out "$OUT/patent_discovery_links.json"
echo "Research snapshot saved: $OUT"
