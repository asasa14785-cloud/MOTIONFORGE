from __future__ import annotations
from pathlib import Path
from typing import Any
from .utils import read_json

APPROVED_STATES = {"approved", "user_owned", "public_domain"}


def validate_rights_ledger(path: str | Path) -> dict[str, Any]:
    """Review rights ledger completeness; does not provide legal clearance."""
    data = read_json(path)
    errors: list[str] = []
    warnings: list[str] = []
    if data.get("schema_version") != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    assets = data.get("assets")
    if not isinstance(assets, list):
        errors.append("assets must be an array")
        assets = []
    seen: set[str] = set()
    for index, asset in enumerate(assets):
        prefix = f"assets[{index}]"
        if not isinstance(asset, dict):
            errors.append(f"{prefix} must be an object")
            continue
        asset_id = str(asset.get("asset_id") or "")
        if not asset_id:
            errors.append(f"{prefix}.asset_id is required")
        elif asset_id in seen:
            errors.append(f"Duplicate asset_id: {asset_id}")
        seen.add(asset_id)
        for field in ("asset_type", "source_url", "license_status", "commercial_use_review"):
            if not asset.get(field):
                errors.append(f"{prefix}.{field} is required")
        if asset.get("license_status") not in APPROVED_STATES:
            warnings.append(f"{asset_id or prefix}: license status is not approved for production")
        if asset.get("commercial_use_review") != "approved":
            warnings.append(f"{asset_id or prefix}: commercial-use review is not approved")
        if not asset.get("license_url") and not asset.get("evidence"):
            warnings.append(f"{asset_id or prefix}: no license URL or evidence recorded")
        if asset.get("asset_type") == "model" and not asset.get("model_weight_license"):
            warnings.append(f"{asset_id or prefix}: model-weight license has not been recorded")
        if asset.get("asset_type") == "dataset" and not asset.get("dataset_license"):
            warnings.append(f"{asset_id or prefix}: dataset license has not been recorded")
        if asset.get("commercial_use_review") in {"restricted", "not_allowed"}:
            errors.append(f"{asset_id or prefix}: asset is not cleared for the intended commercial use")
    blockers = bool(errors or warnings)
    return {
        "valid_structure": not errors,
        "commercial_ready": not blockers,
        "asset_count": len(assets),
        "errors": errors,
        "warnings": warnings,
        "note": "Completeness check only. It is not legal advice or a substitute for reading the actual license/provider terms.",
    }
