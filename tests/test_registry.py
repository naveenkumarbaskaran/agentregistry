import pytest

from agentregistry import (
    AgentManifest,
    AgentRegistry,
    SearchFilter,
    VersionManager,
    search,
)
from agentregistry.exceptions import AgentNotFound


def make_manifest(id="acme.billing", version="1.0.0", **kwargs):
    defaults = dict(
        capabilities=["charge_card", "refund"],
        framework="langgraph",
        tags={"domain": "finance"},
    )
    defaults.update(kwargs)
    return AgentManifest(id=id, version=version, **defaults)


# ── Manifest ─────────────────────────────────────────────────────────────────

def test_manifest_creates():
    m = make_manifest()
    assert m.id == "acme.billing"
    assert m.version == "1.0.0"
    assert m.is_active()


def test_manifest_invalid_id():
    with pytest.raises((ValueError, TypeError)):
        AgentManifest(id="", version="1.0.0")


def test_manifest_invalid_semver():
    with pytest.raises(ValueError):
        AgentManifest(id="x", version="notasemver")


def test_manifest_deprecate():
    m = make_manifest()
    d = m.deprecate()
    assert d.status == "deprecated"
    assert not d.is_active()


def test_manifest_yank():
    m = make_manifest()
    y = m.yank()
    assert y.status == "yanked"


def test_manifest_has_capability():
    m = make_manifest(capabilities=["search", "read_file"])
    assert m.has_capability("search")
    assert not m.has_capability("delete_db")


# ── Registry ──────────────────────────────────────────────────────────────────

def test_registry_publish_and_get():
    r = AgentRegistry()
    m = make_manifest()
    r.publish(m)
    got = r.get("acme.billing")
    assert got.id == "acme.billing"


def test_registry_get_not_found():
    r = AgentRegistry()
    with pytest.raises(AgentNotFound):
        r.get("nonexistent")


def test_registry_publish_duplicate_version_raises():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    with pytest.raises(ValueError):
        r.publish(make_manifest(version="1.0.0"))


def test_registry_get_latest():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    r.publish(make_manifest(version="2.0.0"))
    got = r.get("acme.billing")
    assert got.version == "2.0.0"


def test_registry_get_specific_version():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    r.publish(make_manifest(version="2.0.0"))
    got = r.get("acme.billing", version="1.0.0")
    assert got.version == "1.0.0"


def test_registry_deprecate():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    d = r.deprecate("acme.billing", "1.0.0")
    assert d.status == "deprecated"


def test_registry_yank():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    y = r.yank("acme.billing")
    assert y.status == "yanked"


def test_registry_versions():
    r = AgentRegistry()
    r.publish(make_manifest(version="1.0.0"))
    r.publish(make_manifest(version="1.1.0"))
    versions = r.versions("acme.billing")
    assert "1.0.0" in versions
    assert "1.1.0" in versions


def test_registry_count():
    r = AgentRegistry()
    r.publish(make_manifest(id="a.b", version="1.0.0"))
    r.publish(make_manifest(id="a.c", version="1.0.0"))
    assert r.count() == 2


# ── Search ────────────────────────────────────────────────────────────────────

def test_search_by_capability():
    manifests = [
        make_manifest(id="a", version="1.0.0", capabilities=["search"]),
        make_manifest(id="b", version="1.0.0", capabilities=["charge_card"]),
    ]
    results = search(manifests, SearchFilter(capability="search"))
    assert len(results) == 1
    assert results[0].id == "a"


def test_search_by_framework():
    manifests = [
        make_manifest(id="a", version="1.0.0", framework="langgraph"),
        make_manifest(id="b", version="1.0.0", framework="crewai"),
    ]
    results = search(manifests, SearchFilter(framework="langgraph"))
    assert len(results) == 1
    assert results[0].id == "a"


def test_search_by_tag():
    manifests = [
        make_manifest(id="a", version="1.0.0", tags={"domain": "finance"}),
        make_manifest(id="b", version="1.0.0", tags={"domain": "hr"}),
    ]
    results = search(manifests, SearchFilter(tags={"domain": "finance"}))
    assert len(results) == 1


def test_search_by_query():
    manifests = [
        make_manifest(id="acme.billing", version="1.0.0", description="handles billing"),
        make_manifest(id="acme.hr", version="1.0.0", description="human resources"),
    ]
    results = search(manifests, SearchFilter(query="billing"))
    assert len(results) == 1
    assert results[0].id == "acme.billing"


def test_search_no_results():
    manifests = [make_manifest(version="1.0.0", capabilities=["search"])]
    results = search(manifests, SearchFilter(capability="nonexistent"))
    assert results == []


def test_search_combined_filters():
    manifests = [
        make_manifest(id="a", version="1.0.0", framework="langgraph", tags={"env": "prod"}),
        make_manifest(id="b", version="1.0.0", framework="langgraph", tags={"env": "dev"}),
        make_manifest(id="c", version="1.0.0", framework="crewai", tags={"env": "prod"}),
    ]
    results = search(manifests, SearchFilter(framework="langgraph", tags={"env": "prod"}))
    assert len(results) == 1
    assert results[0].id == "a"


# ── Versioning ────────────────────────────────────────────────────────────────

def test_version_manager_records():
    vm = VersionManager()
    m = make_manifest(version="1.0.0")
    vm.record(m, changelog="Initial")
    vm.record(make_manifest(version="1.1.0"), changelog="Update")
    h = vm.history("acme.billing")
    assert len(h) == 2
    assert h[0].version == "1.0.0"
    assert h[0].changelog == "Initial"


def test_version_manager_latest():
    vm = VersionManager()
    vm.record(make_manifest(version="1.0.0"))
    vm.record(make_manifest(version="2.0.0"))
    assert vm.latest_version("acme.billing") == "2.0.0"


def test_version_manager_empty():
    vm = VersionManager()
    assert vm.latest_version("nonexistent") is None
    assert vm.history("nonexistent") == []


# ── Health ────────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_no_endpoint():
    from agentregistry.health import HealthChecker
    checker = HealthChecker()
    m = make_manifest()
    status = await checker.check(m)
    assert not status.reachable
    assert "no health_check" in status.error
