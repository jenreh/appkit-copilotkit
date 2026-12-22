# appkit-copilotkit

  ![Version](https://img.shields.io/badge/version-0.5.0-blue)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green)](https://github.com/jenreh/appkit-copilotkit/blob/main/LICENSE.md)
  [![Python](https://img.shields.io/badge/python-3.14%2B-orange)](https://www.python.org)

[User guide](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/index.md) • [Example app](https://github.com/jenreh/appkit-copilotkit/tree/main/examples/copilotkit-chat) • [appkit-a2ui](https://github.com/jenreh/appkit-copilotkit/blob/main/components/appkit-a2ui/README.md)

Chats with agents for [Reflex](https://reflex.dev) apps. The user interface is the one of
[CopilotKit](https://www.copilotkit.ai) (v2, version 1.91.0) as Reflex components. The runtime is
a FastAPI router in Python that runs [pydantic-ai](https://ai.pydantic.dev) agents, so you need
no Node server.

```sh
uv add appkit-copilotkit "pydantic-ai-slim[openrouter]"
```

## Use it

Register an agent and mount the router:

```python
from fastapi import FastAPI
from pydantic_ai import Agent

from appkit_copilotkit.backend.runtime import (
    AgentRegistration,
    agent_registry,
    create_copilotkit_router,
)

agent = Agent("openrouter:openrouter/free", defer_model_check=True)
agents = agent_registry()
agents.register(AgentRegistration(agent_id="default", agent=agent))

api = FastAPI()
api.include_router(create_copilotkit_router(agents))
```

Add the chat to a page behind a login of
[appkit-user](https://github.com/jenreh/appkit-user):

```python
from appkit_copilotkit import copilotkit as ck

ck(ck.sidebar())
```

[Build a chat](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/chat.md) has the whole app with the settings and the login.

## What it can do

| You want | Use | Guide |
| --- | --- | --- |
| A chat | `ck.sidebar`, `ck.popup`, `ck.chat` | [Build a chat](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/chat.md) |
| An agent that changes the page | `ck.frontend_tools`, `resolve_tool_call` | [Tools in the browser](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/tools.md#tools-in-the-browser) |
| A question before the agent acts | `ck.human_in_the_loop` | [Approvals](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/tools.md#approvals) |
| The same data in the page and the agent | `ck.agent_state_sync`, `with_state_snapshot` | [Shared state](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/tools.md#shared-state) |
| Answers with charts and forms | `card_payload`, `ck.card_renderers` | [Cards](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/cards.md) |
| Cards that the model designs | `generative_ui_toolset` | [Let the model design cards](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/cards.md#let-the-model-design-cards) |
| Dashboards that appear bit by bit | `a2ui_toolset`, `ck(..., a2ui=True)` | [Surfaces in a chat](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/surfaces.md#in-a-chat) |
| Stored conversations | `conversation_store` | [Settings and threads](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/threads.md) |
| Another model or limit per user | `prepare_run` | [Choose the model per user](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/user/threads.md#choose-the-model-per-user) |

## Good to know

- Every route needs a valid session. A thread can only be used by the user who started it.
- The browser gets a general text when a run fails. The real error is in the log of the server.
- The runs are kept in the memory of one process.
- The [runtime reference](https://github.com/jenreh/appkit-copilotkit/blob/main/agent-plugin/skills/appkit-copilotkit/references/runtime.md)
  describes the routes and events.
