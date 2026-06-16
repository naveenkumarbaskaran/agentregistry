from __future__ import annotations

import logging
import time
from dataclasses import dataclass, field

from agentregistry.manifest import AgentManifest

logger = logging.getLogger("agentregistry.health")


@dataclass
class HealthStatus:
    agent_id: str
    reachable: bool = False
    latency_ms: float = 0.0
    status_code: int = 0
    error: str = ""
    checked_at: float = field(default_factory=time.time)

    @property
    def healthy(self) -> bool:
        return self.reachable and self.status_code == 200


class HealthChecker:
    async def check(self, manifest: AgentManifest) -> HealthStatus:
        if not manifest.health_check:
            return HealthStatus(agent_id=manifest.id, reachable=False, error="no health_check configured")
        t0 = time.monotonic()
        try:
            import httpx
            async with httpx.AsyncClient(timeout=5) as client:
                resp = await client.get(manifest.health_check)
                return HealthStatus(
                    agent_id=manifest.id,
                    reachable=True,
                    latency_ms=(time.monotonic() - t0) * 1000,
                    status_code=resp.status_code,
                )
        except ImportError:
            return HealthStatus(agent_id=manifest.id, reachable=False, error="httpx not installed")
        except Exception as exc:
            return HealthStatus(
                agent_id=manifest.id,
                reachable=False,
                latency_ms=(time.monotonic() - t0) * 1000,
                error=str(exc),
            )
