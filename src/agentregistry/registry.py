from __future__ import annotations

from typing import Any

from agentregistry.health import HealthChecker, HealthStatus
from agentregistry.manifest import AgentManifest
from agentregistry.search import SearchFilter
from agentregistry.search import search as _search
from agentregistry.store import InMemoryStore
from agentregistry.versioning import VersionManager


class AgentRegistry:
    """Central registry for discovering, versioning, and deploying agents.

    Usage::

        registry = AgentRegistry()
        registry.publish(manifest)
        agent = registry.get("acme.billing-agent")
        results = registry.search(capability="charge_card")
    """

    def __init__(
        self,
        store: Any | None = None,
        health_checker: HealthChecker | None = None,
    ) -> None:
        self._store = store or InMemoryStore()
        self._versions = VersionManager()
        self._health = health_checker or HealthChecker()

    def publish(self, manifest: AgentManifest, changelog: str = "") -> AgentManifest:
        existing = self._store.list_by_id(manifest.id)
        if existing:
            versions = [m.version for m in existing]
            if manifest.version in versions:
                raise ValueError(f"Version {manifest.version!r} already published for {manifest.id!r}")
        self._store.save(manifest)
        self._versions.record(manifest, changelog=changelog)
        return manifest

    def get(self, agent_id: str, version: str | None = None) -> AgentManifest:
        if version:
            m = self._store.get(agent_id, version)
        else:
            m = self._store.get_latest(agent_id)
        if m is None:
            from agentregistry.exceptions import AgentNotFound
            raise AgentNotFound(agent_id)
        return m

    def list_all(self) -> list[AgentManifest]:
        return self._store.list_active()

    def search(
        self,
        capability: str | None = None,
        framework: str | None = None,
        tags: dict[str, str] | None = None,
        query: str | None = None,
    ) -> list[AgentManifest]:
        f = SearchFilter(capability=capability, framework=framework, tags=tags or {}, query=query)
        return _search(self._store.list_all(), f)

    def deprecate(self, agent_id: str, version: str) -> AgentManifest:
        m = self.get(agent_id, version=version)
        deprecated = m.deprecate()
        self._store.save(deprecated)
        return deprecated

    def yank(self, agent_id: str, version: str | None = None) -> AgentManifest:
        m = self.get(agent_id, version=version)
        yanked = m.yank()
        self._store.save(yanked)
        return yanked

    def versions(self, agent_id: str) -> list[str]:
        return [m.version for m in self._store.list_by_id(agent_id)]

    async def check_health(self, agent_id: str) -> HealthStatus:
        m = self.get(agent_id)
        return await self._health.check(m)

    def count(self) -> int:
        return self._store.count()
