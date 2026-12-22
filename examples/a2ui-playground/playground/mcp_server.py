"""An MCP server whose tool shows an A2UI surface.

The layout is a resource, which a client loads once. The tool returns only the data.
Clients that don't know A2UI get the data as text. Run it alone with
`uv run python -m playground.mcp_server`.
"""

from typing import Any, Final

from fastmcp import FastMCP

from appkit_a2ui.actions import A2uiAction
from appkit_a2ui.catalogs import mantine_catalog
from appkit_a2ui.fastmcp import a2ui_template, a2ui_tool, register_a2ui_actions
from appkit_a2ui.streaming import compile_spec
from playground.actions import update_data

SURFACE_ID: Final = "status"
TEMPLATE_URI: Final = "a2ui://status"
LAYOUT: Final = """\
root = Stack([title, note, table, restart])
title = Title($/title, 2)
note = Alert($/note, "Last action", "blue", "info")
table = Table([{key: "name", label: "Service"}, {key: "state", label: "State"}], \
$/services)
restart = Button("Restart search", Event("restart", {service: "Search"}))
"""

mcp = FastMCP("a2ui-playground")
a2ui_template(mcp, TEMPLATE_URI, compile_spec(LAYOUT, SURFACE_ID, [mantine_catalog()]))


@a2ui_tool(mcp, resource_uri=TEMPLATE_URI, surface_id=SURFACE_ID)
def service_status() -> dict[str, Any]:
    """Show the state of all services."""
    return {
        "title": "Services",
        "note": "Nothing done yet.",
        "services": _services(search="Down"),
    }


def _services(search: str) -> list[dict[str, str]]:
    return [
        {"name": "Website", "state": "Running"},
        {"name": "Search", "state": search},
    ]


def _on_action(action: A2uiAction) -> list[dict[str, Any]]:
    if action.name != "restart":
        return []
    return [
        update_data(action.surface_id, "/services", _services(search="Running")),
        update_data(action.surface_id, "/note", "Search was restarted."),
    ]


register_a2ui_actions(mcp, _on_action)

if __name__ == "__main__":
    mcp.run()
