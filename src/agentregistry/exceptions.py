from __future__ import annotations


class AgentNotFound(Exception):
    def __init__(self, agent_id: str) -> None:
        self.agent_id = agent_id
        super().__init__(f"Agent not found: {agent_id!r}")


class VersionConflict(Exception):
    def __init__(self, agent_id: str, version: str) -> None:
        super().__init__(f"Version {version!r} already exists for {agent_id!r}")
