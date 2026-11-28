from __future__ import annotations
import requests
import os
from typing import Any

BASE = "https://huggingface.co/api"


def search_hub(query: str, kind: str = "models", limit: int = 12) -> list[dict[str, Any]]:
    if kind not in {"models", "datasets", "spaces"}:
        raise ValueError("kind must be models, datasets, or spaces")
    url = f"{BASE}/{kind}"
    headers = {"User-Agent": "MOTIONFORGE-Research/0.1"}
    token = os.getenv("HF_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(url, params={"search": query, "limit": min(max(limit, 1), 30), "sort": "downloads", "direction": -1}, timeout=30, headers=headers)
    response.raise_for_status()
    data = response.json()
    results = []
    for item in data:
        tags = item.get("tags", [])
        license_tags = [t for t in tags if t.startswith("license:")]
        results.append({
            "kind": f"huggingface_{kind[:-1] if kind.endswith('s') else kind}",
            "id": item.get("id"), "url": f"https://huggingface.co/{item.get('id')}",
            "likes": item.get("likes"), "downloads": item.get("downloads"),
            "last_modified": item.get("lastModified"), "pipeline_tag": item.get("pipeline_tag"),
            "library_name": item.get("library_name"), "license_tags": license_tags,
            "tags": tags[:30], "license_review_required": not bool(license_tags),
            "warning": "Model weights and datasets have independent terms; verify the model card and intended commercial use.",
        })
    return results
