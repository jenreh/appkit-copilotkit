# appkit-a2ui

  ![Version](https://img.shields.io/badge/version-0.5.0-blue)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green)](https://github.com/jenreh/appkit-copilotkit/blob/main/LICENSE.md)
  [![Python](https://img.shields.io/badge/python-3.13%2B-orange)](https://www.python.org)

[Surfaces](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md) • [MCP tools](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/mcp.md) • [Example app](https://github.com/jenreh/appkit-copilotkit/tree/main/examples/a2ui-playground)

[A2UI](https://a2ui.org) 1.0 for [Reflex](https://reflex.dev) apps and
[FastMCP](https://gofastmcp.com) servers. A model, a server or your code describes a user
interface as text, and this package checks it and draws it with Mantine components.

![The text of a dashboard on the left, and the dashboard on the right](https://raw.githubusercontent.com/jenreh/appkit-copilotkit/main/docs/images/playground-express.jpg)

```sh
uv add appkit-a2ui
```

Use it alone, or together with `appkit-copilotkit`, which streams surfaces into a chat.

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

## What it can do

| You want | Use | Guide |
| --- | --- | --- |
| Draw a surface | `compile_spec`, `a2ui_surface` | [On a page](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md#on-a-page) |
| Teach a model the language | `build_a2ui_prompt` | [Write A2UI Express](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md#write-a2ui-express) |
| Draw while a model writes | `SurfaceStream` | [While a model writes](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md#while-a-model-writes) |
| Answer clicks and forms | `a2ui_surface(..., action_url=...)`, `A2uiAction` | [Answer clicks](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md#answer-clicks) |
| Check what a server sends | `validate_messages` | [The client](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/mcp.md#the-client) |

## Give an MCP tool a surface

```sh
uv add "appkit-a2ui[fastmcp]"
```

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

A client that does not know A2UI gets the data as text.
[Surfaces from MCP tools](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/mcp.md) explains the server and the client.
