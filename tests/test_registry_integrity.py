"""Guard the machine-readable registries and schemas against malformed exports."""

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_all_project_json_files_are_valid() -> None:
    candidates = [
        *ROOT.glob("*.json"),
        *ROOT.glob("schemas/**/*.json"),
        *ROOT.glob("examples/**/*.json"),
    ]
    assert candidates, "Expected JSON schemas/examples to be present"
    for path in candidates:
        parsed = json.loads(path.read_text(encoding="utf-8"))
        assert isinstance(parsed, (dict, list)), f"Unexpected JSON root in {path}"


def test_all_registry_yaml_files_are_valid_mappings() -> None:
    registry_files = sorted((ROOT / "registry").glob("*.yaml"))
    assert registry_files, "Expected registry YAML files to be present"
    for path in registry_files:
        parsed = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(parsed, dict), f"Registry must be a YAML mapping: {path}"


def test_edit_plan_and_rights_schemas_declare_draft_and_object_root() -> None:
    for name in ("edit_plan.schema.json", "rights_ledger.schema.json"):
        schema = json.loads((ROOT / "schemas" / name).read_text(encoding="utf-8"))
        assert schema["$schema"].startswith("https://json-schema.org/draft/")
        assert schema["type"] == "object"
        assert isinstance(schema.get("required"), list)
