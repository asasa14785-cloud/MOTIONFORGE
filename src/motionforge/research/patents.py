from __future__ import annotations
from urllib.parse import quote_plus
from typing import Any

TOPICS = {
    "agentic_video_editing": ["automatic video editing semantic understanding shot selection highlight narrative"],
    "motion_event_effects": ["video editing visual audio effects object motion detection motion characteristics"],
    "audio_visual_sync": ["video timeline synchronize visual content audio beats downbeats motion beats"],
    "transcript_graphics": ["video editing transcript text stylization layout mapped visual effects word timestamps"],
    "render_cache": ["digital movie editing frame cache validity invalidation dependency intervals compositor"],
    "audio_ducking": ["multimedia editing automatic audio ducking foreground background signal keyframes RMS"],
    "auto_reframing": ["automatic video stream composition crop zoom tracking target composition aesthetic rules"],
    "asset_retrieval": ["video production retrieve media assets style similarity semantic search timeline"],
    "motion_graphics": ["procedural motion graphics kinetic typography transitions animation engine"],
}


def build_google_patents_search(query: str, topic: str | None = None) -> dict[str, Any]:
    q = query.strip()
    if topic and topic in TOPICS:
        q = " ".join([q, *TOPICS[topic]]) if q else " ".join(TOPICS[topic])
    if not q:
        raise ValueError("Provide a patent query or known topic")
    encoded = quote_plus(q)
    google_url = "https://patents.google.com/xhr/query?url=" + quote_plus("q=(" + q + ")&oq=" + q)
    return {
        "query": q,
        "search_portal": "Patent discovery portals",
        "search_links": {
            "google_patents": google_url,
            "uspto_patent_public_search": "https://ppubs.uspto.gov/pubwebapp/",
            "uspto_patent_center": "https://patentcenter.uspto.gov/",
            "wipo_patentscope": "https://patentscope.wipo.int/search/en/search.jsf",
            "epo_espacenet_query": f"https://worldwide.espacenet.com/patent/search?q={encoded}",
        },
        "verification_required": True,
        "note": "Discovery links only. Verify claims, family members, jurisdiction and legal events at official patent-office sources. This is not a freedom-to-operate opinion.",
    }
