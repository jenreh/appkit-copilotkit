# Build a chat

At the end of this page you have an app with a login and an agent that looks up orders. The
[CopilotKit example](../examples/copilotkit-chat.md) shows more, such as approvals and cards.

![The chat talks to the runtime in your app. The runtime runs the agent.](../diagrams/chat.svg)

## 1. Install

```sh
uv init --bare demo
cd demo
uv add appkit-copilotkit aiosqlite "pydantic-ai-slim[openrouter]"
```

`aiosqlite` is the driver for the SQLite database of this app. The extra of pydantic-ai belongs
to the provider of your model. Others are `openai`, `anthropic` and `google`.

## 2. Add the settings

Create `configuration/config.yaml`:

```yaml
profile: local
app:
  version: "0.1.0"
  name: demo
  logging: logging.yaml
  database:
    type: sqlite
    url: sqlite+aiosqlite:///demo.db
    encryption_key: secret:app-db-encryption-key
  authentication:
    server_url: http://localhost
    server_port: 3000
    email_provider:
      provider: mock
  copilotkit: {}
  chat:
    model: openrouter:openrouter/free
    api_key: secret:openrouter-api-key
```

- `authentication` belongs to the login. The runtime answers only signed-in users.
- `copilotkit` has the [settings of the runtime](threads.md#settings). Here all have their
  default.
- `chat` is the model. `openrouter/free` is a router of [OpenRouter](https://openrouter.ai) that
  chooses a free model for each request.
- `secret:` reads a value from the environment or from the file `.env`.

Create an empty file `demo/__init__.py`, and `demo/configuration.py`:

```python
from appkit_commons.configuration.configuration import ApplicationConfig
from appkit_commons.registry import service_registry
from appkit_copilotkit.configuration import CopilotKitAgentConfig, CopilotKitConfig
from appkit_user.configuration import AuthenticationConfiguration


class AppConfig(ApplicationConfig):
    authentication: AuthenticationConfiguration
    copilotkit: CopilotKitConfig
    chat: CopilotKitAgentConfig


service_registry().configure(AppConfig)
```

Create `rxconfig.py`. Reflex reads it before your app, so the settings are loaded in time:

```python
import reflex as rx

import demo.configuration  # noqa: F401  loads the settings first

config = rx.Config(app_name="demo", frontend_port=3000)
```

## 3. Write the agent

Create `demo/agent.py`:

```python
from pydantic_ai import Agent
from pydantic_ai.models import Model

ORDERS = {"17": "on its way", "18": "delivered"}


def create_agent(model: Model) -> Agent:
    agent = Agent(
        model,
        instructions="You answer questions about orders. Look each order up. Be brief.",
    )

    @agent.tool_plain
    def find_order(number: str) -> str:
        """Look up an order by its number."""
        return ORDERS.get(number, "There is no such order.")

    return agent
```

The model reads the docstring and the types of a tool, so write them for the model.

## 4. Write the app

Create `demo/demo.py`:

```python
from typing import Any

import reflex as rx
from fastapi import FastAPI
from reflex.event import EventSpec

import appkit_mantine as mn
from appkit_commons.registry import service_registry
from appkit_copilotkit import copilotkit as ck
from appkit_copilotkit.backend.runtime import (
    AgentRegistration,
    agent_registry,
    conversation_store,
    create_copilotkit_router,
)
from appkit_copilotkit.configuration import build_model
from appkit_user.authentication import add_session_guard, install_session_filter
from appkit_user.authentication.templates import authenticated_page
from appkit_user.user_management.pages import (
    create_login_page,
    create_password_reset_confirm_page,
)
from demo.agent import create_agent
from demo.configuration import AppConfig

create_login_page(rx.page)
create_password_reset_confirm_page(rx.page)


class ChatState(rx.State):
    @rx.event
    def show_error(self, info: dict[str, Any]) -> EventSpec:
        return rx.toast.error(info["message"])


@authenticated_page(route="/", title="Orders")
def orders() -> rx.Component:
    return rx.box(
        mn.title("Orders", p="md"),
        ck(
            ck.run_events(agent_id="orders", on_run_error=ChatState.show_error),
            ck.sidebar(agent_id="orders"),
            agent_id="orders",
        ),
    )


def create_api() -> FastAPI:
    settings = service_registry().get(AppConfig)
    agents = agent_registry()
    agent = create_agent(build_model(settings.chat))
    agents.register(AgentRegistration(agent_id="orders", agent=agent))
    api = FastAPI()
    api.include_router(
        create_copilotkit_router(
            agents, conversation_store=conversation_store(settings.copilotkit)
        )
    )
    return api


app = rx.App(api_transformer=[create_api(), add_session_guard])
install_session_filter(app)
```

- `ck(...)` is the provider. Every chat, tool and card goes inside it.
- `ck.run_events` tells your state when a run fails, for example because the limit of the free
  models is reached. Without it, the user gets no answer and no message.

## 5. Create the keys and the first user

Get a key at <https://openrouter.ai/settings/keys>. Write it to `.env`, together with your email
address and a first password. The password needs 12 characters with an upper case letter, a
lower case letter, a digit and a special character.

```text
openrouter-api-key=<your key>
app-admin-email=<your email address>
app-admin-password=<a first password>
```

```sh
uv run appkit-auth init-db-key
uv run appkit-auth init-db
uv run appkit-auth bootstrap-admin
```

> [!WARNING]
> Keep `.env` out of Git.

## 6. Start the app

```sh
uv run reflex run
```

Open <http://localhost:3000>. After the first login you set a new password and sign in with it.
The pages of appkit-user are in German. They show the logo `assets/img/appkit_logo.svg`, so add a
file with this name, and `appkit_logo_dark.svg` for the dark mode. Then ask "Where is my order 17?".

If something is wrong, look at [Problems](problems.md).

## Choose how the chat looks

| Component | Shows |
| --- | --- |
| `ck.sidebar()` | A chat at the side of the page |
| `ck.popup()` | A button that opens a chat |
| `ck.chat()` | A chat in the page. Give the element around it a height |

All three have these arguments:

| Argument | Meaning |
| --- | --- |
| `agent_id` | The agent that answers |
| `thread_id` | The [conversation](threads.md#keep-the-conversation-of-a-page) to show |
| `labels` | Other texts, for example `{"chatInputPlaceholder": "Ask about an order"}` |

`ck.sidebar` and `ck.popup` also have `is_modal_default_open`.

More parts go next to the chat:

- `ck.chat_suggestions(suggestions=[{"title": "Order 17", "message": "Where is order 17?"}])`
  shows buttons with questions.
- `ck.run_events(...)` also has `on_run_started` and `on_run_finished`. An error has a `code`, for
  example `model_rate_limited`, and a `message`.
- `ck.loading_frame(ck(...))` shows a placeholder until the chat is loaded.

## Next steps

- [Let the agent change the page, or ask before it acts](tools.md)
- [Answer with charts and forms](cards.md)
- [Keep the conversations in the database](threads.md)
- [Test the agent without a model](testing.md)
