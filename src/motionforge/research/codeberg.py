from __future__ import annotations
import requests
from typing import Any

API = "https://codeberg.org/api/v1/repos/search"


def search_codeberg(query: str, limit: int = 10) -> list[dict[str, Any]]:
    response = requests.get(API, params={"q": query, "limit": min(max(int(limit), 1), 30), "sort": "updated"}, headers={"User-Agent": "MOTIONFORGE-Research/0.1"}, timeout=30)
    response.raise_for_status()
    payload = response.json()
    items = payload.get("data", []) if isinstance(payload, dict) else payload
    out = []
    for item in items:
        out.append({
            "kind": "codeberg_repository", "name": item.get("full_name"),
            "url": item.get("html_url"), "description": item.get("description"),
            "updated_at": item.get("updated_at"), "archived": item.get("archived"),
            "stars": item.get("stars_count"), "forks": item.get("forks_count"),
            "license_review_required": True,
            "note": "Codeberg search response may omit license details; inspect repository files before use.",
        })
    return out
