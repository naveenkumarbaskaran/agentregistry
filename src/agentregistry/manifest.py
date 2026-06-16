from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentManifest:
    """Describes a registered agent — its capabilities, dependencies, and requirements.

    Usage::

        manifest = AgentManifest(
            id="acme.billing-agent",
            version="1.2.0",
            description="Handles billing for enterprise tenants",
            capabilities=["charge_card", "refund", "read_balance"],
            framework="langgraph",
            tags={"domain": "finance"},
        )
    """

    id: str
    version: str
    description: str = ""
    capabilities: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    policies: list[str] = field(default_factory=list)
    tags: dict[str, str] = field(default_factory=dict)
    framework: str = "custom"
    runtime: str = "python3.11"
    author: str = ""
    license: str = "Apache-2.0"
    health_check: str | None = None
    schema_version: str = "1.0"
    status: str = "active"
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.id:
            raise ValueError("AgentManifest.id is required")
        if not self.version:
            raise ValueError("AgentManifest.version is required")
        self._validate_semver(self.version)

    @staticmethod
    def _validate_semver(version: str) -> None:
        parts = version.split(".")
        if len(parts) < 2:
            raise ValueError(f"Version must be semver (X.Y.Z): {version!r}")
        for p in parts:
            base = p.split("-")[0].split("+")[0]
            if not base.isdigit():
                raise ValueError(f"Invalid semver component: {p!r}")

    def deprecate(self) -> AgentManifest:
        from dataclasses import replace
        return replace(self, status="deprecated", updated_at=time.time())

    def yank(self) -> AgentManifest:
        from dataclasses import replace
        return replace(self, status="yanked", updated_at=time.time())

    def is_active(self) -> bool:
        return self.status == "active"

    def has_capability(self, cap: str) -> bool:
        return cap in self.capabilities

    def __repr__(self) -> str:
        return f"AgentManifest(id={self.id!r}, v{self.version}, status={self.status})"


class ManifestStatus:
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    YANKED = "yanked"


class AgentCapability:
    """Common capability constants."""
    SEARCH = "search"
    READ_FILE = "read_file"
    WRITE_FILE = "write_file"
    CODE_EXECUTE = "code_execute"
    WEB_BROWSE = "web_browse"
    DATABASE_READ = "database_read"
    DATABASE_WRITE = "database_write"
    SEND_EMAIL = "send_email"
    CHARGE_CARD = "charge_card"
    CALL_API = "call_api"
