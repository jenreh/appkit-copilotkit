<div align="center">

# appkit-copilotkit

  **Agent chats and generated user interfaces for Reflex**

  ![Version](https://img.shields.io/badge/version-0.6.0-blue)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green)](https://github.com/jenreh/appkit-copilotkit/blob/main/LICENSE.md)
  [![Python](https://img.shields.io/badge/python-3.14%2B-orange)](https://www.python.org)

  [Try it](#try-it) • [Chats](#appkit-copilotkit-for-chats) • [Surfaces](#appkit-a2ui-for-surfaces) • [User guide](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/index.md) • [Developer guide](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/developer/index.md)

</div>

---

This repository has two packages for [Reflex](https://reflex.dev) apps:

| You want | Package | What you get |
| --- | --- | --- |
| A chat with an agent | [appkit-copilotkit](#appkit-copilotkit-for-chats) | The chat of [CopilotKit](https://www.copilotkit.ai) as Reflex components, and a runtime in Python for [pydantic-ai](https://ai.pydantic.dev) agents |
| User interfaces that a model or an MCP server describes | [appkit-a2ui](#appkit-a2ui-for-surfaces) | [A2UI](https://a2ui.org) 1.0 with charts, tables, maps and forms from Mantine |

`appkit-copilotkit` uses `appkit-a2ui`, so an agent can also draw surfaces in a chat. Use
`appkit-a2ui` alone if your app has no chat.

![An agent has added todos to the list on the page, and asks before it clears the list](https://raw.githubusercontent.com/jenreh/appkit-copilotkit/main/docs/images/chat-todos.jpg)

## Try it

You need [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev).

```sh
git clone https://github.com/jenreh/appkit-copilotkit.git
cd appkit-copilotkit
task example:a2ui
```

| Command | Shows | Address | You need |
| --- | --- | --- | --- |
| `task example:a2ui` | An editor for surfaces, and a surface from an MCP tool | <http://localhost:3001> | Nothing |
| `task example:chat` | Three agents: a shared todo list with approvals, cards with charts and forms, surfaces with a map | <http://localhost:3000> | A free key from [OpenRouter](https://openrouter.ai/settings/keys). The first start asks for it |

The [example pages](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/examples/index.md)
have things to try and explain the code. [appkit](https://github.com/jenreh/appkit) has more pages
with these packages, such as a route planner.

## appkit-copilotkit for chats

- A sidebar, a popup or a chat inside the page
- No Node server. The runtime is a FastAPI router in your app
- Tools that run on the server, and tools that change the page in the browser
- Approval by the user before an agent does something important
- A state that the agent and the page share
- Cards with charts and forms, written in Python or designed by the model
- Stored conversations, encrypted in your database
- Every route needs a login from [appkit-user](https://github.com/jenreh/appkit-user)

```sh
uv add appkit-copilotkit "pydantic-ai-slim[openrouter]"
```

```python
import reflex as rx
from pydantic_ai import Agent

from appkit_copilotkit import copilotkit as ck
from appkit_copilotkit.backend.runtime import AgentRegistration, agent_registry

agent = Agent("openrouter:openrouter/free", defer_model_check=True)
agent_registry().register(AgentRegistration(agent_id="default", agent=agent))


def chat() -> rx.Component:
    return ck(ck.sidebar())
```

[Build your first chat](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/chat.md)
shows the whole app, from the installation to the first answer.

## appkit-a2ui for surfaces

- A catalog of 33 Mantine components, from a title to a chart and a map
- A compiler that draws a surface while the model still writes it
- Checks for every message before the browser draws it
- A prompt that teaches a model to write surfaces
- Helpers for [FastMCP](https://gofastmcp.com) servers whose tools have a user interface
- Works with Python 3.13 and needs no login and no database

```sh
uv add appkit-a2ui
```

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

[Draw surfaces](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md)
explains the language and how your app answers clicks.

## Skills for coding agents

The folder `agent-plugin` has one skill per package. They teach Claude Code and other agents
how to use the packages. In Claude Code:

```text
/plugin marketplace add jenreh/appkit-copilotkit
/plugin install appkit-copilotkit@appkit-copilotkit
```

## Contributing

The [developer guide](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/developer/index.md)
explains the setup. Branch names follow
[BRANCHING.md](https://github.com/jenreh/appkit-copilotkit/blob/main/BRANCHING.md).
Report security problems as described in
[SECURITY.md](https://github.com/jenreh/appkit-copilotkit/blob/main/SECURITY.md).

## License

[MIT](https://github.com/jenreh/appkit-copilotkit/blob/main/LICENSE.md)
