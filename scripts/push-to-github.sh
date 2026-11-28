#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
REMOTE_URL="${1:-}"
if [[ -z "$REMOTE_URL" ]]; then
  echo "Usage: scripts/push-to-github.sh https://github.com/USER/MOTIONFORGE.git" >&2
  exit 2
fi
cd "$ROOT"
git init
git add .
git commit -m "Initial MOTIONFORGE agent-first post-production system"
git branch -M main
if git remote get-url origin >/dev/null 2>&1; then
  git remote set-url origin "$REMOTE_URL"
else
  git remote add origin "$REMOTE_URL"
fi
git push -u origin main
