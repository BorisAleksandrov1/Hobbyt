from __future__ import annotations

import asyncio
import json
import logging
from typing import Any

from mcp.server.lowlevel import Server
from mcp.server.lowlevel.helper_types import ReadResourceContents
from mcp.server.stdio import stdio_server
from mcp.types import Resource, TextContent, Tool
from pydantic import AnyUrl

from .resources import RESOURCE_HANDLERS, RESOURCES
from .tools import TOOL_HANDLERS, TOOLS


logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger(__name__)
SERVER_NAME = "hobbyt-marketplace"


def _text_response(message: str) -> list[TextContent]:
    return [TextContent(type="text", text=message)]


def _resource_error(message: str) -> list[ReadResourceContents]:
    return [ReadResourceContents(content=json.dumps({"error": message}, indent=2), mime_type="application/json")]


def create_server() -> Server:
    app = Server(SERVER_NAME)

    @app.list_tools()
    async def list_tools() -> list[Tool]:
        LOGGER.info("Listing %s tools", len(TOOLS))
        return TOOLS

    @app.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]:
        LOGGER.info("Tool call: %s", name)
        handler = TOOL_HANDLERS.get(name)
        if handler is None:
            return _text_response(f"Unknown tool: {name}")

        try:
            return handler(arguments)
        except Exception as exc:  # pragma: no cover - defensive logging path
            LOGGER.exception("Tool %s failed", name)
            return _text_response(f"Tool {name} failed: {exc}")

    @app.list_resources()
    async def list_resources() -> list[Resource]:
        LOGGER.info("Listing %s resources", len(RESOURCES))
        return RESOURCES

    @app.read_resource()
    async def read_resource(uri: AnyUrl) -> list[ReadResourceContents]:
        uri_str = str(uri)
        LOGGER.info("Resource read: %s", uri_str)
        handler = RESOURCE_HANDLERS.get(uri_str)
        if handler is None:
            return _resource_error(f"Unknown resource: {uri_str}")

        try:
            return handler()
        except Exception as exc:  # pragma: no cover - defensive logging path
            LOGGER.exception("Resource %s failed", uri_str)
            return _resource_error(str(exc))

    return app


async def main() -> None:
    app = create_server()
    LOGGER.info("Starting %s MCP server", SERVER_NAME)
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())

