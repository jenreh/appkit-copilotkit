"""The part of a chat app that shows the surface of an MCP tool.

It talks to `mcp_server` in the same process. `Client` also takes the address of a server.
"""

import json
from typing import Any

from fastmcp import Client
from mcp.client.extension import advertise

from appkit_a2ui.actions import A2uiAction
from appkit_a2ui.catalogs import resolve_catalogs
from appkit_a2ui.constants import MCP_ACTION_TOOL, MCP_EXTENSION_ID
from appkit_a2ui.validation import validate_messages
from playground.actions import update_data
from playground.mcp_server import mcp


def _client() -> Client:
    # Without this extension the server sends only text.
    return Client(mcp, extensions=[advertise(MCP_EXTENSION_ID, {})])


async def call_tool(name: str) -> tuple[str, list[dict[str, Any]]]:
    """The surface of a tool: its id, and the layout together with the data."""
    async with _client() as client:
        result = await client.call_tool(name)
        surface = (result.meta or {})[MCP_EXTENSION_ID]
        layout = await client.read_resource(surface["resourceUri"])
    surface_id = surface["structuredContentSurfaceId"]
    data = update_data(surface_id, "/", result.structured_content)
    return surface_id, _checked([*json.loads(layout[0].text), data])


async def send_action(action: A2uiAction) -> list[dict[str, Any]]:
    """Hand a click to the server and return its messages."""
    async with _client() as client:
        result = await client.call_tool(MCP_ACTION_TOOL, action.wire())
    return _checked(
        message
        for content in result.content
        if content.type == "resource"
        for message in json.loads(content.resource.text)
    )


def _checked(messages: Any) -> list[dict[str, Any]]:
    """Never draw what a server sends without a check."""
    found = list(messages)
    return validate_messages(found, resolve_catalogs()) if found else []
