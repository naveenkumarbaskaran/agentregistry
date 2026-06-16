from __future__ import annotations

from dataclasses import dataclass, field

from agentregistry.manifest import AgentManifest


@dataclass
class SearchFilter:
    capability: str | None = None
    framework: str | None = None
    tags: dict[str, str] = field(default_factory=dict)
    query: str | None = None
    status: str = "active"


def search(manifests: list[AgentManifest], f: SearchFilter) -> list[AgentManifest]:
    results = []
    for m in manifests:
        if f.status and m.status != f.status:
            continue
        if f.capability and not m.has_capability(f.capability):
            continue
        if f.framework and m.framework != f.framework:
            continue
        if f.tags:
            if not all(m.tags.get(k) == v for k, v in f.tags.items()):
                continue
        if f.query:
            q = f.query.lower()
            if q not in m.id.lower() and q not in m.description.lower():
                continue
        results.append(m)
    return results
