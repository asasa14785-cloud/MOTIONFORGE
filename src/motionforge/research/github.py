from __future__ import annotations
import os
import requests
from typing import Any

API = "https://api.github.com/search/repositories"


def search_repositories(query: str, limit: int = 12) -> list[dict[str, Any]]:
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "MOTIONFORGE-Research/0.1"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    response = requests.get(API, params={"q": query, "sort": "updated", "order": "desc", "per_page": min(max(limit, 1), 30)}, headers=headers, timeout=30)
    response.raise_for_status()
    items = response.json().get("items", [])
    results = []
    for repo in items:
        lic = repo.get("license") or {}
        results.append({
            "kind": "github_repository", "name": repo.get("full_name"), "url": repo.get("html_url"),
            "description": repo.get("description"), "stars": repo.get("stargazers_count"),
            "forks": repo.get("forks_count"), "updated_at": repo.get("updated_at"),
            "pushed_at": repo.get("pushed_at"), "archived": repo.get("archived"),
            "license_spdx": lic.get("spdx_id"), "language": repo.get("language"),
            "topics": repo.get("topics", []), "default_branch": repo.get("default_branch"),
            "license_review_required": not bool(lic.get("spdx_id")),
        })
    return results


def inspect_repository(full_name: str) -> dict[str, Any]:
    """Inspect GitHub repository metadata and tree signals; does not clone or execute code."""
    parts = full_name.strip().strip("/").split("/")
    if len(parts) != 2 or not all(parts):
        raise ValueError("Repository must be OWNER/NAME")
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "MOTIONFORGE-Research/0.1"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    root = f"https://api.github.com/repos/{parts[0]}/{parts[1]}"
    response = requests.get(root, headers=headers, timeout=30)
    response.raise_for_status()
    repo = response.json()
    branch = repo.get("default_branch") or "main"
    tree_response = requests.get(f"{root}/git/trees/{branch}", params={"recursive": "1"}, headers=headers, timeout=60)
    paths = []
    if tree_response.ok:
        paths = [x.get("path", "") for x in tree_response.json().get("tree", [])]
    lower_paths = [p.lower() for p in paths]
    test_paths = [p for p in lower_paths if p.startswith(("tests/", "test/")) or "/tests/" in p or "/test/" in p]
    ci_paths = [p for p in lower_paths if p.startswith((".github/workflows/", ".gitlab-ci", ".circleci/"))]
    docs_paths = [p for p in lower_paths if p.startswith(("docs/", "documentation/")) or p in {"readme.md", "readme.rst"}]
    lic = repo.get("license") or {}
    pushed = repo.get("pushed_at")
    archived = bool(repo.get("archived"))
    disabled = bool(repo.get("disabled"))
    risks = []
    if archived: risks.append("ARCHIVED")
    if disabled: risks.append("DISABLED")
    if not lic.get("spdx_id"): risks.append("LICENSE_MISSING_OR_UNCLASSIFIED")
    if not paths: risks.append("REPOSITORY_TREE_NOT_READABLE_OR_UNAVAILABLE")
    if not test_paths: risks.append("NO_TEST_PATH_DETECTED")
    if not ci_paths: risks.append("NO_CI_PATH_DETECTED")
    return {
        "kind": "github_repository_inspection",
        "name": repo.get("full_name"), "url": repo.get("html_url"),
        "description": repo.get("description"), "created_at": repo.get("created_at"),
        "updated_at": repo.get("updated_at"), "pushed_at": pushed,
        "archived": archived, "disabled": disabled,
        "default_branch": branch, "license_spdx": lic.get("spdx_id"),
        "stars": repo.get("stargazers_count"), "forks": repo.get("forks_count"),
        "open_issues": repo.get("open_issues_count"), "topics": repo.get("topics", []),
        "tree_paths_count": len(paths), "test_paths_detected": test_paths[:40],
        "ci_paths_detected": ci_paths[:30], "docs_paths_detected": docs_paths[:30],
        "package_manifests": [p for p in paths if p.lower().endswith(("pyproject.toml", "package.json", "cargo.toml", "go.mod", "requirements.txt"))][:40],
        "risk_flags": risks,
        "decision": "MANUAL_REVIEW_REQUIRED",
        "note": "Tree-path heuristics are not proof of build quality, security or license scope. Review dependency manifests, release history, advisories and all bundled assets before sandbox installation.",
    }
