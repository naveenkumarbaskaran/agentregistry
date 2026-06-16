from __future__ import annotations

import time
from dataclasses import dataclass, field

from agentregistry.manifest import AgentManifest


@dataclass
class ManifestVersion:
    agent_id: str
    version: str
    changelog: str = ""
    published_at: float = field(default_factory=time.time)


class VersionManager:
    def __init__(self) -> None:
        self._history: dict[str, list[ManifestVersion]] = {}

    def record(self, manifest: AgentManifest, changelog: str = "") -> ManifestVersion:
        mv = ManifestVersion(agent_id=manifest.id, version=manifest.version, changelog=changelog)
        self._history.setdefault(manifest.id, []).append(mv)
        return mv

    def history(self, agent_id: str) -> list[ManifestVersion]:
        return list(self._history.get(agent_id, []))

    def latest_version(self, agent_id: str) -> str | None:
        h = self._history.get(agent_id, [])
        return h[-1].version if h else None
