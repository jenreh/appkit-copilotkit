# Build a chat

This page builds a small app with one agent. The
[CopilotKit example](../examples/copilotkit-chat.md) is a finished app with a login.

## Install

```sh
uv add appkit-copilotkit "pydantic-ai-slim[openrouter]"
```

The extra of pydantic-ai belongs to the provider of your model. Others are `openai`,
`anthropic` and `google`.

## Add the login

Every route of the runtime needs a signed-in user. Set up
[appkit-user](https://github.com/jenreh/appkit-user/blob/main/docs/user/reflex.md) first.

## Add the settings

Add the settings to the configuration of your app:

```python
from appkit_commons.configuration.configuration import ApplicationConfig
from appkit_copilotkit.configuration import CopilotKitConfig
from appkit_user.configuration import AuthenticationConfiguration


class AppConfig(ApplicationConfig):
    authentication: AuthenticationConfiguration
    copilotkit: CopilotKitConfig
```

```yaml
app:
  copilotkit:
    agents:
      default:
        model: openrouter:openrouter/free
        api_key: secret:openrouter-api-key
        instructions: You are a helpful assistant. Answer briefly.
```

`secret:openrouter-api-key` reads the key from the environment or the file `.env`.
`openrouter/free` is a router of [OpenRouter](https://openrouter.ai) that chooses a free
model for each request. All values are in [Settings and threads](threads.md).

## Mount the runtime

```python
import reflex as rx
from fastapi import FastAPI

from appkit_copilotkit.backend.runtime import (
    agent_registry,
    conversation_store,
    create_copilotkit_router,
    register_configured_agents,
)
from appkit_copilotkit.configuration import copilotkit_config
from appkit_user.authentication import add_session_guard, install_session_filter

config = copilotkit_config()
agents = agent_registry()
register_configured_agents(agents, config)

api = FastAPI()
api.include_router(
    create_copilotkit_router(agents, conversation_store=conversation_store(config))
)

app = rx.App(api_transformer=[api, add_session_guard])
install_session_filter(app)
```

## Add the chat to a page

```python
from appkit_copilotkit import copilotkit as ck


@authenticated_page(route="/", title="Assistant", template=app_layout)
def assistant() -> rx.Component:
    return rx.box(rx.heading("My page"), ck(ck.sidebar()))
```

| Component | Shows |
| --- | --- |
| `ck.sidebar()` | A chat at the side of the page |
| `ck.popup()` | A button that opens a chat |
| `ck.chat()` | A chat in the page. Give the element around it a height |

`ck(...)` is the provider. Everything else goes inside it.

## Write the agent in code

An agent with tools is written in Python and registered under an id:

```python
from pydantic_ai import Agent

from appkit_copilotkit.backend.runtime import AgentRegistration

support = Agent(
    "openrouter:openrouter/free",
    instructions="You answer questions about orders. Be brief.",
    defer_model_check=True,
)


@support.tool_plain
async def find_order(order_id: str) -> str:
    """Look up an order by its id."""
    ...


agents.register(AgentRegistration(agent_id="support", agent=support))
```

The page then uses `ck(ck.sidebar(agent_id="support"), agent_id="support")`. A string as the
model reads the key from `OPENROUTER_API_KEY`. Use `build_model(...)` to take the key from
your settings, as the example does.

## Problems

| You see | Reason |
| --- | --- |
| Error 401 | Nobody is signed in, or the page is public |
| Error 403 `origin_refused` | `server_url` and `server_port` of the login are not the address in the browser |
| Error 403 `Thread access denied` | Another user started this conversation |
| `Agent not found` | The `agent_id` of the page is not registered |
