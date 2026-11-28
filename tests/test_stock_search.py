from motionforge.research import stock


class FakeResponse:
    def __init__(self, payload):
        self.payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self.payload


def test_pexels_search_requires_key_and_normalizes_video(monkeypatch, tmp_path):
    monkeypatch.delenv("PEXELS_API_KEY", raising=False)
    try:
        stock.search_pexels("industrial robot")
    except RuntimeError as exc:
        assert "PEXELS_API_KEY" in str(exc)
    else:
        raise AssertionError("Missing Pexels key should fail")

    monkeypatch.setenv("PEXELS_API_KEY", "test-secret")
    monkeypatch.setenv("MOTIONFORGE_CACHE_DIR", str(tmp_path))
    monkeypatch.setattr(stock.requests, "get", lambda *a, **k: FakeResponse({"videos": [{
        "id": 7, "url": "https://pexels.com/video/7", "duration": 3,
        "width": 1280, "height": 720, "video_files": [{"width": 1280, "height": 720, "fps": 30, "link": "https://cdn.invalid/file.mp4"}],
        "user": {"name": "Artist", "url": "https://pexels.com/@artist"}
    }]}))
    result = stock.search_pexels("industrial robot", "videos", 2)
    assert result[0]["id"] == 7
    assert result[0]["commercial_use_review"] == "pending"
    assert result[0]["auto_download"] is False


def test_pixabay_results_are_cached_and_error_redacts_api_key(monkeypatch, tmp_path):
    monkeypatch.setenv("PIXABAY_API_KEY", "secret-do-not-leak")
    monkeypatch.setenv("MOTIONFORGE_CACHE_DIR", str(tmp_path))
    calls = {"count": 0}

    def fake_get(*args, **kwargs):
        calls["count"] += 1
        return FakeResponse({"hits": [{"id": 9, "pageURL": "https://pixabay.com/videos/9", "user": "artist", "duration": 4, "videos": {"medium": {"width": 1280, "height": 720, "url": "https://cdn.invalid/clip.mp4"}}}]})

    monkeypatch.setattr(stock.requests, "get", fake_get)
    first = stock.search_pixabay("industrial robot", "videos", 1)
    second = stock.search_pixabay("industrial robot", "videos", 1)
    assert calls["count"] == 1
    assert first == second
    assert first[0]["commercial_use_review"] == "pending"

    def bad_get(*args, **kwargs):
        import requests
        response = requests.Response()
        response.status_code = 401
        request = requests.Request("GET", "https://pixabay.com/api/videos/?key=secret-do-not-leak").prepare()
        response.request = request
        raise requests.HTTPError("Unauthorized", response=response, request=request)

    monkeypatch.setattr(stock.requests, "get", bad_get)
    # Clear the cache path to force the failing request.
    for path in tmp_path.glob("pixabay_*.json"):
        path.unlink()
    try:
        stock.search_pixabay("different query", "videos", 1)
    except RuntimeError as exc:
        assert "secret-do-not-leak" not in str(exc)
        assert "redacted" in str(exc)
    else:
        raise AssertionError("Expected sanitized API failure")
