from __future__ import annotations
import os
import requests
from typing import Any

API = "https://gitlab.com/api/v4/projects"


def search_gitlab(query: str, limit: int = 10) -> list[dict[str, Any]]:
    headers = {"User-Agent": "MOTIONFORGE-Research/0.1"}
    token = os.getenv("GITLAB_TOKEN")
    if token:
        headers["PRIVATE-TOKEN"] = token
    response = requests.get(API, params={"search": query, "simple": "true", "per_page": min(max(int(limit), 1), 30), "order_by": "last_activity_at", "sort": "desc"}, headers=headers, timeout=30)
    response.raise_for_status()
    out = []
    for project in response.json():
        license_data = project.get("license") or {}
        out.append({
            "kind": "gitlab_project", "name": project.get("path_with_namespace"),
            "url": project.get("web_url"), "description": project.get("description"),
            "last_activity_at": project.get("last_activity_at"), "archived": project.get("archived"),
            "stars": project.get("star_count"), "forks": project.get("forks_count"),
            "license_name": license_data.get("name"), "license_key": license_data.get("key"),
            "license_review_required": not bool(license_data),
        })
    return out
