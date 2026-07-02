from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


DEFAULT_REGISTRY_PATH = (
    Path(__file__).resolve().parents[1] / "configs" / "mcp_servers.yaml"
)


@dataclass(frozen=True)
class McpServerConfig:
    name: str
    url: str
    transport: str
    enabled: bool = True
    description: str = ""
    timeout_seconds: int = 30


class McpServerRegistry:
    """
    Loads MCP server registry from YAML.

    This registry is used by:
    - direct Python client
    - FastAPI gateway
    - LangGraph adapter
    - SLIM/A2A adapter
    """

    def __init__(self, config_path: str | Path | None = None):
        self.config_path = Path(config_path) if config_path else DEFAULT_REGISTRY_PATH
        self._servers: dict[str, McpServerConfig] = {}

    def load(self) -> "McpServerRegistry":
        if not self.config_path.exists():
            raise FileNotFoundError(f"MCP server registry not found: {self.config_path}")

        raw_data = yaml.safe_load(self.config_path.read_text()) or {}
        raw_servers = raw_data.get("mcp_servers", {})

        if not isinstance(raw_servers, dict):
            raise ValueError("Invalid registry format: 'mcp_servers' must be a mapping")

        servers: dict[str, McpServerConfig] = {}

        for server_key, server_data in raw_servers.items():
            if not isinstance(server_data, dict):
                raise ValueError(f"Invalid config for server: {server_key}")

            name = str(server_data.get("name") or server_key)
            url = str(server_data.get("url") or "").strip()
            transport = str(server_data.get("transport") or "").strip()

            if not url:
                raise ValueError(f"Missing url for MCP server: {server_key}")

            if transport != "streamable_http":
                raise ValueError(
                    f"Unsupported transport for {server_key}: {transport}. "
                    "Only 'streamable_http' is supported in M11."
                )

            servers[name] = McpServerConfig(
                name=name,
                url=url,
                transport=transport,
                enabled=bool(server_data.get("enabled", True)),
                description=str(server_data.get("description") or ""),
                timeout_seconds=int(server_data.get("timeout_seconds") or 30),
            )

        self._servers = servers
        return self

    def list_servers(self, enabled_only: bool = False) -> list[McpServerConfig]:
        servers = list(self._servers.values())

        if enabled_only:
            servers = [server for server in servers if server.enabled]

        return servers

    def get_server(self, server_name: str) -> McpServerConfig:
        server = self._servers.get(server_name)

        if server is None:
            available = ", ".join(sorted(self._servers.keys()))
            raise KeyError(
                f"MCP server '{server_name}' not found. Available servers: {available}"
            )

        if not server.enabled:
            raise ValueError(f"MCP server '{server_name}' is disabled")

        return server

    def as_dict(self, enabled_only: bool = False) -> dict[str, Any]:
        return {
            server.name: {
                "name": server.name,
                "url": server.url,
                "transport": server.transport,
                "enabled": server.enabled,
                "description": server.description,
                "timeout_seconds": server.timeout_seconds,
            }
            for server in self.list_servers(enabled_only=enabled_only)
        }


def load_registry(config_path: str | Path | None = None) -> McpServerRegistry:
    return McpServerRegistry(config_path=config_path).load()
