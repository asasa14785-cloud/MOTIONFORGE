from __future__ import annotations
import re
import requests
from typing import Any

ATOM = "http://www.w3.org/2005/Atom"


def search_arxiv(query: str, limit: int = 10) -> list[dict[str, Any]]:
    """Search arXiv Atom API. Returned preprints require quality/reproduction review."""
    if not query.strip():
        raise ValueError("query must not be empty")
    params = {"search_query": f'all:"{query.strip()}"', "start": 0, "max_results": min(max(int(limit), 1), 20), "sortBy": "submittedDate", "sortOrder": "descending"}
    response = requests.get("https://export.arxiv.org/api/query", params=params, timeout=40, headers={"User-Agent": "MOTIONFORGE-Research/0.1"})
    response.raise_for_status()
    import xml.etree.ElementTree as ET
    root = ET.fromstring(response.text)
    results = []
    for entry in root.findall(f"{{{ATOM}}}entry"):
        title = " ".join((entry.findtext(f"{{{ATOM}}}title") or "").split())
        summary = " ".join((entry.findtext(f"{{{ATOM}}}summary") or "").split())
        link = next((x.attrib.get("href") for x in entry.findall(f"{{{ATOM}}}link") if x.attrib.get("type") == "text/html"), None)
        pdf = next((x.attrib.get("href") for x in entry.findall(f"{{{ATOM}}}link") if x.attrib.get("title") == "pdf"), None)
        authors = [a.findtext(f"{{{ATOM}}}name") for a in entry.findall(f"{{{ATOM}}}author")]
        results.append({"kind": "arxiv_paper", "title": title, "summary": summary[:1800], "url": link, "pdf": pdf,
                        "published": entry.findtext(f"{{{ATOM}}}published"), "updated": entry.findtext(f"{{{ATOM}}}updated"),
                        "authors": authors, "review_status": "PREPRINT_REQUIRES_REPRODUCTION_AND_LICENSE_REVIEW"})
    return results
