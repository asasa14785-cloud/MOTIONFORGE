import pytest
from motionforge.core.cache import DependencyCache


def test_downstream_invalidation(tmp_path):
    cache = DependencyCache(tmp_path)
    graph = {
        "a": {"inputs": {"x": 1}, "depends_on": []},
        "b": {"inputs": {"y": 1}, "depends_on": ["a"]},
        "c": {"inputs": {"z": 1}, "depends_on": []},
    }
    first = cache.update(graph)
    assert set(first["invalidated"]) == {"a", "b", "c"}
    second = cache.update(graph)
    assert second["reusable"] == ["a", "b", "c"]
    graph["a"]["inputs"]["x"] = 2
    third = cache.update(graph)
    assert set(third["invalidated"]) == {"a", "b"}
    assert third["reusable"] == ["c"]


def test_cache_rejects_missing_dependency(tmp_path):
    cache = DependencyCache(tmp_path)
    with pytest.raises(ValueError):
        cache.update({"a": {"inputs": {}, "depends_on": ["missing"]}})


def test_cache_rejects_cycle(tmp_path):
    cache = DependencyCache(tmp_path)
    with pytest.raises(ValueError):
        cache.update({"a": {"inputs": {}, "depends_on": ["b"]}, "b": {"inputs": {}, "depends_on": ["a"]}})
