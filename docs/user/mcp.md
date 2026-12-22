# Surfaces from MCP tools

A tool of a [FastMCP](https://gofastmcp.com) server can have a user interface. The server sends
the layout once and then only the data. Clients that don't know A2UI get the data as text.

```sh
uv add "appkit-a2ui[fastmcp]"
```

## The server

```python
from fastmcp import FastMCP

from appkit_a2ui.catalogs import mantine_catalog
from appkit_a2ui.constants import A2UI_VERSION
from appkit_a2ui.fastmcp import a2ui_template, a2ui_tool, register_a2ui_actions
from appkit_a2ui.streaming import compile_spec

LAYOUT = """\
root = Stack([title, state, restart])
title = Title("Search", 2)
state = Badge($/state)
restart = Button("Restart", Event("restart"))
"""

mcp = FastMCP("status")
a2ui_template(
    mcp, "a2ui://status", compile_spec(LAYOUT, "status", [mantine_catalog()])
)


@a2ui_tool(mcp, resource_uri="a2ui://status", surface_id="status")
def search_status() -> dict[str, str]:
    """Show the state of the search."""
    return {"state": "Down"}


def on_action(action):
    change = {"surfaceId": action.surface_id, "path": "/state", "value": "Running"}
    return [{"version": A2UI_VERSION, "updateDataModel": change}]


register_a2ui_actions(mcp, on_action)
```

`a2ui_tool` puts the returned data into the data model of the layout. `register_a2ui_actions`
adds the tools `a2ui_action` and `a2ui_error`, which the client calls after a click.

## The client

A client says that it knows A2UI, or it gets only text:

```python
from fastmcp import Client
from mcp.client.extension import advertise

from appkit_a2ui.constants import MCP_EXTENSION_ID

client = Client(server, extensions=[advertise(MCP_EXTENSION_ID, {})])
```

The result of the tool names the layout and the surface in `result.meta["org.a2ui/ui"]`. The file
[mcp_host.py](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/a2ui-playground/playground/mcp_host.py)
of the playground shows how to load both and how to forward a click.

> [!WARNING]
> Check what a server sends with `validate_messages` before you draw it.
