#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
python -m compileall -q src tests
pytest -q
python - <<'PY'
from pathlib import Path
import json
import yaml
root = Path('.')
json_files = sorted(root.glob('schemas/**/*.json')) + sorted(root.glob('examples/**/*.json'))
yaml_files = sorted((root / 'registry').glob('*.yaml'))
for path in json_files:
    json.loads(path.read_text(encoding='utf-8'))
for path in yaml_files:
    parsed = yaml.safe_load(path.read_text(encoding='utf-8'))
    if not isinstance(parsed, dict):
        raise SystemExit(f'Invalid registry root: {path}')
print(f'Release metadata validation passed: {len(json_files)} JSON, {len(yaml_files)} YAML')
PY
