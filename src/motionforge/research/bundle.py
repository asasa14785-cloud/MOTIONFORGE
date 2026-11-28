from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from typing import Any

from .assets import search_openverse, search_polyhaven
from .github import search_repositories
from .gitlab import search_gitlab
from .codeberg import search_codeberg
from .huggingface import search_hub
from .papers import search_arxiv
from .patents import build_google_patents_search
from .stock import search_pexels, search_pixabay

DEFAULT_PROVIDERS = ("github", "gitlab", "codeberg", "huggingface_models", "arxiv", "openverse_images", "polyhaven", "pexels_videos", "pixabay_videos", "patents")


def research_everywhere(
    query: str,
    *,
    limit: int = 8,
    providers: tuple[str, ...] | list[str] | None = None,
    patent_topic: str | None = None,
) -> dict[str, Any]:
    """Search multiple public catalogs in parallel; never downloads or executes results."""
    query = query.strip()
    if not query:
        raise ValueError("query must not be empty")
    selected = tuple(providers or DEFAULT_PROVIDERS)
    supported = set(DEFAULT_PROVIDERS) | {"huggingface_datasets", "huggingface_spaces", "openverse_audio"}
    invalid = sorted(set(selected) - supported)
    if invalid:
        raise ValueError(f"Unsupported research providers: {', '.join(invalid)}")
    cap = min(max(int(limit), 1), 20)

    def execute(provider: str):
        if provider == "github":
            return search_repositories(query, cap)
        if provider == "gitlab":
            return search_gitlab(query, cap)
        if provider == "codeberg":
            return search_codeberg(query, cap)
        if provider.startswith("huggingface_"):
            kind = provider.removeprefix("huggingface_")
            return search_hub(query, kind, cap)
        if provider == "arxiv":
            return search_arxiv(query, cap)
        if provider == "openverse_images":
            return search_openverse(query, "images", cap)
        if provider == "openverse_audio":
            return search_openverse(query, "audio", cap)
        if provider == "polyhaven":
            return search_polyhaven(query, cap)
        if provider.startswith("pexels_"):
            return search_pexels(query, provider.removeprefix("pexels_"), cap)
        if provider.startswith("pixabay_"):
            return search_pixabay(query, provider.removeprefix("pixabay_"), cap)
        if provider == "patents":
            return build_google_patents_search(query, patent_topic)
        raise ValueError(provider)

    results: dict[str, Any] = {}
    errors: dict[str, str] = {}
    with ThreadPoolExecutor(max_workers=min(6, len(selected) or 1)) as pool:
        futures = {pool.submit(execute, provider): provider for provider in selected}
        for future in as_completed(futures):
            provider = futures[future]
            try:
                results[provider] = future.result()
            except Exception as exc:  # one catalog outage must not erase other results
                errors[provider] = f"{type(exc).__name__}: {exc}"

    return {
        "query": query,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "providers_requested": list(selected),
        "results": results,
        "provider_errors": errors,
        "policy": {
            "auto_download": False,
            "auto_clone": False,
            "auto_execute": False,
            "license_review_required": True,
            "patent_results_are_discovery_only": True,
        },
        "next_actions": [
            "Inspect repository activity, releases, issues, dependency health, security and license before cloning.",
            "Open model cards and check model-weight, dataset and commercial-use terms independently.",
            "Verify each stock/asset item's source page and rights before downloading or using it.",
            "Read patent claims and family/legal events in official patent-office sources; this report is not an FTO opinion.",
            "Install shortlisted code only in a disposable sandbox, pin commit hashes and record checksums.",
        ],
    }
