from __future__ import annotations
import requests
from typing import Any


def search_openverse(query: str, kind: str = "images", limit: int = 12) -> list[dict[str, Any]]:
    if kind not in {"images", "audio"}:
        raise ValueError("kind must be images or audio")
    # Do not download from Openverse automatically: each original item's license
    # and source page must be checked and recorded before production use.
    r = requests.get(f"https://api.openverse.org/v1/{kind}/", params={"q": query, "page_size": min(max(limit, 1), 20), "license": "cc0,pdm,by,by-sa"}, timeout=30, headers={"User-Agent": "MOTIONFORGE/0.1 (asset research)"})
    r.raise_for_status()
    payload = r.json()
    out = []
    for item in payload.get("results", []):
        out.append({
            "kind": f"openverse_{kind[:-1]}", "title": item.get("title"), "creator": item.get("creator"),
            "url": item.get("url"), "foreign_landing_url": item.get("foreign_landing_url"),
            "license": item.get("license"), "license_version": item.get("license_version"),
            "attribution": item.get("attribution"), "source": item.get("source"),
            "thumbnail": item.get("thumbnail"), "download": item.get("download"),
            "rights_review": "REQUIRED_PER_ITEM",
        })
    return out


def search_polyhaven(query: str, limit: int = 12) -> list[dict[str, Any]]:
    # Assets are CC0; API integrations must credit Poly Haven and send a unique UA.
    headers = {"User-Agent": "MOTIONFORGE-AssetBrowser/0.1 (contact: local-user)"}
    r = requests.get("https://api.polyhaven.com/assets", headers=headers, timeout=60)
    r.raise_for_status()
    data = r.json()
    terms = set(query.lower().split())
    ranked = []
    for asset_id, item in data.items():
        text = " ".join([str(item.get("name", "")), str(item.get("description", "")), " ".join(item.get("tags", [])), str(item.get("category", ""))]).lower()
        score = sum(1 for term in terms if term in text)
        if score:
            ranked.append((score, asset_id, item))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    return [{
        "kind": "polyhaven_asset", "id": aid, "name": item.get("name"), "description": item.get("description"),
        "category": item.get("category"), "tags": item.get("tags", []), "max_resolution": item.get("max_resolution"),
        "license": "CC0-1.0", "commercial_allowed": True,
        "api_credit_required": "Powered by Poly Haven", "url": f"https://polyhaven.com/a/{aid}", "match_score": score,
    } for score, aid, item in ranked[:limit]]
