# Draw surfaces

[A2UI](https://a2ui.org) describes a user interface as data. A model, a server or your code
writes the description, and `appkit-a2ui` draws it with Mantine. To try it, run
`task example:a2ui` in a checkout of the repository.

![The text of a dashboard on the left, and the dashboard on the right](../images/playground-express.jpg)

## On a page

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

`compile_spec` checks the text and raises `A2uiSpecError` with a readable message if it is
wrong. The messages can also be a state variable.

## Write A2UI Express

- Each line is `name = Component(...)`. The arguments have a fixed order, and `_` skips one.
- `root` comes first. Then the surface appears while the rest is written.
- `$/path = value` puts data into the data model, and `$/path` reads it.
- Inputs write to the path that they show: `TextInput("Name", $/form/name)`.
- `Event("name", {key: $/path})` says what a click sends.

`build_a2ui_prompt()` returns these rules together with all components and their arguments. Use
it to teach a model, or read it yourself:

```sh
uv run python -c "from appkit_a2ui.prompts import build_a2ui_prompt; print(build_a2ui_prompt())"
```

## Answer clicks

Give the surface the address of a route in your app:

```python
from reflex.config import get_config

url = f"{get_config().api_url}/api/a2ui"
a2ui_surface(PageState.messages, "trip", action_url=url)
```

The address needs the `api_url`, because Reflex serves the pages from another port while you
develop.

The browser posts `{"kind": "action", "payload": {...}}`. The route returns messages, for
example new data:

```python
from appkit_a2ui.actions import A2uiAction
from appkit_a2ui.constants import A2UI_VERSION


class SurfaceEvent(BaseModel):
    kind: str
    payload: A2uiAction


@api.post("/api/a2ui")
async def click(event: SurfaceEvent) -> dict[str, list[dict[str, Any]]]:
    place = str(event.payload.context.get("id", ""))
    change = {
        "surfaceId": event.payload.surface_id,
        "path": "/selected",
        "value": place,
    }
    return {"messages": [{"version": A2UI_VERSION, "updateDataModel": change}]}
```

> [!WARNING]
> This route is public until you protect it. `A2uiAction` checks the form and the size of a
> click, but not whether the user may do this.

## While a model writes

`SurfaceStream` takes the text piece by piece. `snapshot()` returns the surface so far:

```python
async def draw(model_output: AsyncIterator[str]) -> None:
    stream = SurfaceStream("trip", [mantine_catalog()])
    async for text in model_output:
        if stream.feed(text).changed:
            show(stream.snapshot())
    show(stream.close())
```

To replace a surface that the browser already shows, send `deleteSurface` first. Creating it
twice is an error. The [A2UI playground](../examples/a2ui-playground.md) does this.

## In a chat

With `appkit-copilotkit` you need no route and no stream. Give the agent the tools, mark it with
`a2ui=True`, and do the same with the provider:

```python
from appkit_copilotkit.a2ui_tools import a2ui_toolset

agent = Agent(model, toolsets=[a2ui_toolset()])
agents.register(AgentRegistration(agent_id="surfaces", agent=agent, a2ui=True))

ck(ck.sidebar(agent_id="surfaces"), agent_id="surfaces", a2ui=True)
```

A click comes back to the agent, which changes the data of the surface. For an agent from the
settings, set `a2ui: true`.

## Limits

- A surface has at most 400 components and 24 levels.
- Links have to be http or https. Images can also be `data:` URLs.
- Functions that call a server are not supported. Use an `Event`.
