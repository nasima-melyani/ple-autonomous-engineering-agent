"""Lazy, allow-listed MCP discovery and dispatch over the official TaskBridge.

Only servers declared by the evaluator in session.mcp_servers are reachable.
The manager never accepts or constructs arbitrary URLs.
"""
from __future__ import annotations

import asyncio
from typing import Any

import taskbridge


class MCPManager:
    """Per-task MCP client registry with lazy initialization and tool checks."""

    def __init__(self, session: taskbridge.Session):
        self.session = session
        self._clients: dict[str, taskbridge.MCPClient] = {}
        self._catalogues: dict[str, dict[str, dict[str, Any]]] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    def _descriptors(self) -> dict[str, dict[str, Any]]:
        result = {}
        for descriptor in self.session.mcp_servers:
            name = descriptor.get("name")
            url = descriptor.get("url")
            transport = descriptor.get("transport", "streamable-http")
            if (
                isinstance(name, str) and name
                and isinstance(url, str) and url
                and transport in ("streamable-http", "http")
            ):
                result[name] = descriptor
        return result

    async def _load(self, server_name: str) -> dict[str, dict[str, Any]]:
        descriptors = self._descriptors()
        if server_name not in descriptors:
            raise ValueError(
                f"Unknown MCP server {server_name!r}; available: "
                f"{', '.join(sorted(descriptors)) or '(none)'}"
            )
        if server_name in self._catalogues:
            return self._catalogues[server_name]
        lock = self._locks.setdefault(server_name, asyncio.Lock())
        async with lock:
            if server_name in self._catalogues:
                return self._catalogues[server_name]
            descriptor = descriptors[server_name]
            client = taskbridge.MCPClient(
                self.session, descriptor["url"], client="ple-engineering-agent"
            )
            await client.initialize()
            tools = await client.list_tools()
            catalogue = {
                item["name"]: item
                for item in tools
                if isinstance(item.get("name"), str) and item["name"]
            }
            self._clients[server_name] = client
            self._catalogues[server_name] = catalogue
            return catalogue

    async def find(self, query: str, limit: int = 8) -> dict[str, Any]:
        """Search names/descriptions in task-provided MCP servers."""
        query = str(query or "").strip().casefold()
        if not query:
            raise ValueError("query must not be empty")
        matches = []
        errors = []
        for server_name in sorted(self._descriptors()):
            try:
                catalogue = await self._load(server_name)
                for name, spec in catalogue.items():
                    description = str(spec.get("description") or "")
                    haystack = f"{name} {description}".casefold()
                    score = sum(1 for token in query.split() if token in haystack)
                    if score:
                        matches.append({
                            "server_name": server_name,
                            "tool_name": name,
                            "description": description[:1200],
                            "inputSchema": spec.get("inputSchema", {}),
                            "_score": score,
                        })
            except Exception as exc:
                errors.append(f"{server_name}: {type(exc).__name__}: {exc}")
        matches.sort(key=lambda item: (-item["_score"], item["server_name"], item["tool_name"]))
        for item in matches:
            item.pop("_score", None)
        return {
            "matches": matches[:max(1, min(int(limit), 12))],
            "server_errors": errors,
            "servers_seen": len(self._descriptors()),
        }

    async def call(
        self, server_name: str, tool_name: str, arguments: dict[str, Any]
    ) -> dict[str, Any]:
        """Call only a tool previously advertised by the selected task server."""
        if not isinstance(arguments, dict):
            raise ValueError("arguments must be a JSON object")
        catalogue = await self._load(server_name)
        if tool_name not in catalogue:
            raise ValueError(
                f"Tool {tool_name!r} is not advertised by server {server_name!r}"
            )
        result = await self._clients[server_name].call_tool(tool_name, arguments)
        return {
            "server_name": server_name,
            "tool_name": tool_name,
            "isError": bool(result.get("isError", False)),
            "content": result.get("content", []),
            "structuredContent": result.get("structuredContent"),
        }
