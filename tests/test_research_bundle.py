from motionforge.research import bundle


def test_research_bundle_collects_results_and_isolates_provider_failures(monkeypatch):
    monkeypatch.setattr(bundle, "search_repositories", lambda q, limit: [{"name": "a"}])
    monkeypatch.setattr(bundle, "search_gitlab", lambda q, limit: (_ for _ in ()).throw(RuntimeError("rate limited")))
    monkeypatch.setattr(bundle, "search_codeberg", lambda q, limit: [{"name": "c"}])
    monkeypatch.setattr(bundle, "search_hub", lambda q, kind, limit: [{"id": "hf/model"}])
    monkeypatch.setattr(bundle, "search_arxiv", lambda q, limit: [{"title": "paper"}])
    monkeypatch.setattr(bundle, "search_openverse", lambda q, kind, limit: [{"title": kind}])
    monkeypatch.setattr(bundle, "search_polyhaven", lambda q, limit: [{"id": "asset"}])
    monkeypatch.setattr(bundle, "build_google_patents_search", lambda q, topic: {"query": q, "search_links": {}})
    result = bundle.research_everywhere("motion graphics", providers=["github", "gitlab", "codeberg", "huggingface_models", "arxiv", "openverse_images", "polyhaven", "patents"])
    assert result["results"]["github"][0]["name"] == "a"
    assert result["results"]["codeberg"][0]["name"] == "c"
    assert "gitlab" in result["provider_errors"]
    assert result["policy"]["auto_execute"] is False


def test_research_bundle_rejects_unknown_provider():
    try:
        bundle.research_everywhere("motion", providers=["random-site"])
    except ValueError as exc:
        assert "Unsupported" in str(exc)
    else:
        raise AssertionError("Unknown provider should fail")
