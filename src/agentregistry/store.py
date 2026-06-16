from __future__ import annotations

from collections import defaultdict

from agentregistry.manifest import AgentManifest


class InMemoryStore:
    def __init__(self) -> None:
        self._data: dict[str, dict[str, AgentManifest]] = defaultdict(dict)

    def save(self, manifest: AgentManifest) -> None:
        self._data[manifest.id][manifest.version] = manifest

    def get(self, agent_id: str, version: str) -> AgentManifest | None:
        return self._data.get(agent_id, {}).get(version)

    def get_latest(self, agent_id: str) -> AgentManifest | None:
        versions = self._data.get(agent_id, {})
        if not versions:
            return None
        active = [m for m in versions.values() if m.is_active()]
        if active:
            return max(active, key=lambda m: m.created_at)
        return max(versions.values(), key=lambda m: m.created_at)

    def list_by_id(self, agent_id: str) -> list[AgentManifest]:
        return list(self._data.get(agent_id, {}).values())

    def list_all(self) -> list[AgentManifest]:
        result: list[AgentManifest] = []
        for versions in self._data.values():
            result.extend(versions.values())
        return result

    def list_active(self) -> list[AgentManifest]:
        latest = []
        for agent_id in self._data:
            m = self.get_latest(agent_id)
            if m and m.is_active():
                latest.append(m)
        return latest

    def count(self) -> int:
        return len(self._data)
