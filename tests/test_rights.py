import json
from motionforge.core.rights import validate_rights_ledger


def test_rights_ledger_pending_asset_blocks_commercial_ready(tmp_path):
    payload = {
        "schema_version": "1.0.0",
        "assets": [{
            "asset_id": "font-01", "asset_type": "font", "source_url": "https://example.org/font",
            "license_status": "review_required", "commercial_use_review": "pending",
            "license_url": None, "evidence": []
        }]
    }
    path = tmp_path / "rights.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    report = validate_rights_ledger(path)
    assert report["valid_structure"] is True
    assert report["commercial_ready"] is False
    assert len(report["warnings"]) >= 2


def test_rights_ledger_approved_evidenced_asset_passes(tmp_path):
    payload = {
        "schema_version": "1.0.0",
        "assets": [{
            "asset_id": "texture-01", "asset_type": "image", "source_url": "https://example.org/texture",
            "license_status": "approved", "commercial_use_review": "approved",
            "license_url": "https://example.org/license", "evidence": ["license page reviewed"]
        }]
    }
    path = tmp_path / "rights.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    report = validate_rights_ledger(path)
    assert report["commercial_ready"] is True
    assert report["errors"] == []
    assert report["warnings"] == []
