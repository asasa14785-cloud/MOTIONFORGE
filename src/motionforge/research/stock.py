from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any

import requests

USER_AGENT = "MOTIONFORGE-AssetResearch/0.1"


def _cache_path(provider: str, query: str, kind: str, params: dict[str, Any]) -> Path:
    root = Path(os.getenv("MOTIONFORGE_CACHE_DIR", Path.home() / ".cache" / "motionforge" / "research"))
    key = json.dumps({"provider": provider, "query": query, "kind": kind, "params": params}, sort_keys=True)
    digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
    return root / f"{provider}_{digest}.json"


def _cached_get_json(provider: str, url: str, *, params: dict[str, Any], headers: dict[str, str], ttl_seconds: int) -> dict[str, Any]:
    cache_file = _cache_path(provider, str(params.get("query") or params.get("q") or ""), str(params.get("kind") or ""), params)
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if time.time() - float(cached.get("cached_at", 0)) < ttl_seconds:
                return cached["payload"]
        except Exception:
            pass
    response = requests.get(url, params=params, headers=headers, timeout=40)
    response.raise_for_status()
    payload = response.json()
    cache_file.parent.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps({"cached_at": time.time(), "payload": payload}, ensure_ascii=False), encoding="utf-8")
    return payload


def search_pexels(query: str, kind: str = "videos", limit: int = 10, orientation: str | None = None, size: str | None = None) -> list[dict[str, Any]]:
    """Search Pexels using an existing API key; results are never auto-downloaded."""
    if kind not in {"videos", "photos"}:
        raise ValueError("Pexels kind must be videos or photos")
    key = os.getenv("PEXELS_API_KEY")
    if not key:
        raise RuntimeError("PEXELS_API_KEY is not set. Pexels API key issuance was reported paused on 2026-11-28; use an existing key if available.")
    per_page = min(max(int(limit), 1), 30)
    params: dict[str, Any] = {"query": query, "per_page": per_page}
    if orientation:
        params["orientation"] = orientation
    if size and kind == "videos":
        params["size"] = size
    endpoint = "https://api.pexels.com/v1/videos/search" if kind == "videos" else "https://api.pexels.com/v1/search"
    payload = _cached_get_json("pexels", endpoint, params=params, headers={"Authorization": key, "User-Agent": USER_AGENT}, ttl_seconds=3600)
    items = payload.get("videos" if kind == "videos" else "photos", [])
    out = []
    for item in items:
        if kind == "videos":
            files = sorted(item.get("video_files", []), key=lambda x: (x.get("width", 0) * x.get("height", 0), x.get("fps", 0)), reverse=True)
            best = files[0] if files else {}
            user = item.get("user") or {}
            out.append({
                "kind": "pexels_video", "id": item.get("id"), "url": item.get("url"),
                "creator": user.get("name"), "creator_url": user.get("url"),
                "duration_seconds": item.get("duration"), "width": item.get("width"), "height": item.get("height"),
                "preview_image": item.get("image"), "best_file_url": best.get("link"),
                "best_file_width": best.get("width"), "best_file_height": best.get("height"),
                "best_file_fps": best.get("fps"), "provider": "Pexels",
                "license_status": "provider_terms_review_required", "commercial_use_review": "pending",
                "attribution": "Show a prominent Pexels link in the product/search UI; credit creator when possible.",
                "auto_download": False,
            })
        else:
            user_name = item.get("photographer")
            out.append({
                "kind": "pexels_photo", "id": item.get("id"), "url": item.get("url"),
                "creator": user_name, "creator_url": item.get("photographer_url"),
                "alt": item.get("alt"), "width": item.get("width"), "height": item.get("height"),
                "preview_image": (item.get("src") or {}).get("medium"),
                "original_url": (item.get("src") or {}).get("original"), "provider": "Pexels",
                "license_status": "provider_terms_review_required", "commercial_use_review": "pending",
                "attribution": "Show a prominent Pexels link in the product/search UI; credit photographer when possible.",
                "auto_download": False,
            })
    return out


def search_pixabay(query: str, kind: str = "videos", limit: int = 10, orientation: str = "horizontal") -> list[dict[str, Any]]:
    """Search Pixabay; stores API responses locally for the provider's 24h cache guidance."""
    if kind not in {"videos", "images"}:
        raise ValueError("Pixabay kind must be videos or images")
    key = os.getenv("PIXABAY_API_KEY")
    if not key:
        raise RuntimeError("PIXABAY_API_KEY is not set; add your key to the local environment only.")
    params: dict[str, Any] = {"key": key, "q": query[:100], "per_page": min(max(int(limit), 1), 20)}
    if kind == "images":
        params.update({"image_type": "all", "orientation": orientation})
        endpoint = "https://pixabay.com/api/"
    else:
        params.update({"video_type": "all"})
        endpoint = "https://pixabay.com/api/videos/"
    try:
        payload = _cached_get_json("pixabay", endpoint, params=params, headers={"User-Agent": USER_AGENT}, ttl_seconds=86400)
    except requests.RequestException as exc:
        # Pixabay requires the API key in the query string; never leak the full request URL.
        status = getattr(getattr(exc, "response", None), "status_code", None)
        suffix = f" (HTTP {status})" if status else ""
        raise RuntimeError(f"Pixabay API request failed{suffix}; API key was redacted.") from None
    items = payload.get("hits", [])
    out = []
    for item in items:
        common = {
            "id": item.get("id"), "url": item.get("pageURL"), "creator": item.get("user"),
            "creator_id": item.get("user_id"), "tags": item.get("tags"), "provider": "Pixabay",
            "license_status": "pixabay_content_license_review_required", "commercial_use_review": "pending",
            "attribution": "Show a Pixabay source link when presenting search results. Verify current Content License and restrictions.",
            "auto_download": False,
        }
        if kind == "videos":
            variants = item.get("videos") or {}
            best = variants.get("large") or variants.get("medium") or variants.get("small") or {}
            out.append({"kind": "pixabay_video", **common, "duration_seconds": item.get("duration"),
                        "width": best.get("width"), "height": best.get("height"), "preview_image": item.get("userImageURL"),
                        "best_file_url": best.get("url"), "best_file_size": best.get("size")})
        else:
            out.append({"kind": "pixabay_image", **common, "width": item.get("imageWidth"),
                        "height": item.get("imageHeight"), "preview_image": item.get("previewURL"),
                        "large_image_url": item.get("largeImageURL")})
    return out
