# appkit-a2ui

  ![Version](https://img.shields.io/badge/version-0.5.0-blue)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green)](https://github.com/jenreh/appkit-copilotkit/blob/main/LICENSE.md)
  [![Python](https://img.shields.io/badge/python-3.13%2B-orange)](https://www.python.org)

[Surfaces](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md) • [MCP tools](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/mcp.md) • [Example app](https://github.com/jenreh/appkit-copilotkit/tree/main/examples/a2ui-playground)

A2UI v1.0 for Reflex: catalogs (the standard basic catalog and an
appkit Mantine catalog with charts, tables and a MapLibre map), streaming
compilation of A2UI Express, validation, model prompts, the user-action
messages, a FastMCP helper and the Mantine renderer (`AppkitA2uiSurface`).

Use it alone in a Reflex app or an MCP server, or together with `appkit-copilotkit`,
which streams surfaces into a chat (`ck(..., a2ui=True)`).

## Draw a surface

```python
import json

import reflex as rx

from appkit_a2ui.catalogs import mantine_catalog
from appkit_a2ui.components import a2ui_surface
from appkit_a2ui.streaming import compile_spec

SPEC = """\
root = Stack([title, chart])
title = Title("Sales", 2)
$/sales = [{region: "EMEA", value: 120}, {region: "APAC", value: 90}]
chart = BarChart($/sales, "region", [{name: "value", label: "Revenue"}])
"""


def sales() -> rx.Component:
    messages = compile_spec(SPEC, "sales", [mantine_catalog()])
    return a2ui_surface(json.dumps(messages), "sales")
```

`SurfaceStream` compiles the text while a model writes it, `build_a2ui_prompt()` teaches a
model the language, and `a2ui_surface(..., action_url=...)` sends clicks to your route.

## FastMCP server (extra `fastmcp`, FastMCP 4)

```python
from fastmcp import FastMCP
from appkit_a2ui.fastmcp import a2ui_template, a2ui_tool, register_a2ui_actions

mcp = FastMCP("dash")
a2ui_template(mcp, "a2ui://dash", TEMPLATE_MESSAGES)  # layout, cached by the client


@a2ui_tool(mcp, resource_uri="a2ui://dash", surface_id="dash", name="dashboard")
def dashboard() -> dict:
    return {"title": "Sales"}  # bound to the surface as its data model


register_a2ui_actions(mcp, lambda action: [])  # a2ui_action / a2ui_error
```

Without the client capability `org.a2ui/ui` the tool returns plain text only.
The tool's text result is the JSON of the data, so clients that only see the
text (the assistant) can still bind it.
