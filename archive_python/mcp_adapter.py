"""MCP-ready integration boundary.

This stub keeps the product architecture honest without inventing a vendor API.
Replace LocalMCPAdapter methods with real MCP client calls when connecting to
job boards, ATS systems, student records, calendars, or email services.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Protocol


class MCPToolAdapter(Protocol):
    def call_tool(self, tool_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        ...


@dataclass
class LocalMCPAdapter:
    enabled: bool = False

    def call_tool(self, tool_name: str, payload: dict[str, Any]) -> dict[str, Any]:
        return {
            "tool": tool_name,
            "status": "stubbed",
            "enabled": self.enabled,
            "message": "MCP boundary reached. Wire a real MCP client here; verify current SDK docs.",
            "payload_keys": sorted(payload.keys()),
        }
