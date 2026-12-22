# Test your agents

A real model is slow, costs money and answers differently each time. In tests, replace it with a
function that decides what the "model" says. pydantic-ai has `FunctionModel` for this.

These tests are for the app from [Build a chat](chat.md).

```sh
uv add --dev pytest pytest-asyncio
```

## Test the tools

Create `tests/test_agent.py`:

```python
import pytest
from pydantic_ai.messages import (
    ModelMessage,
    ModelResponse,
    TextPart,
    ToolCallPart,
    ToolReturnPart,
)
from pydantic_ai.models.function import AgentInfo, FunctionModel

from demo.agent import create_agent


def look_up_first(messages: list[ModelMessage], info: AgentInfo) -> ModelResponse:
    """Calls the tool, and then repeats what the tool returned."""
    part = messages[-1].parts[-1]
    if isinstance(part, ToolReturnPart):
        return ModelResponse([TextPart(f"It is {part.content}.")])
    return ModelResponse([ToolCallPart("find_order", {"number": "17"})])


@pytest.mark.asyncio
async def test_the_agent_looks_up_the_order() -> None:
    agent = create_agent(FunctionModel(look_up_first))

    result = await agent.run("Where is order 17?")

    assert result.output == "It is on its way."
```

This test checks the tool and how it is registered. It does not check whether a real model calls
the tool. Try that by hand after each change of the instructions or of a docstring.

```sh
uv run python -m pytest
```

`python -m` puts the project folder on the path, so the tests find `demo`.

## Test the routes

Create `tests/test_routes.py`. It runs the runtime without a browser and replaces the login:

```python
import json

import pytest
from appkit_auth.fastapi import require_session
from appkit_auth.users import User
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic_ai.models.function import FunctionModel

from appkit_copilotkit.backend.runtime import (
    AgentRegistration,
    AgentRegistry,
    create_copilotkit_router,
)
from demo.agent import create_agent


async def say_hello(messages, info):
    yield "Hello"


@pytest.fixture
def client() -> TestClient:
    agents = AgentRegistry()
    agent = create_agent(FunctionModel(stream_function=say_hello))
    agents.register(AgentRegistration(agent_id="orders", agent=agent))
    app = FastAPI()
    app.include_router(create_copilotkit_router(agents))
    app.dependency_overrides[require_session] = lambda: User(id=1, is_verified=True)
    return TestClient(app)


def test_the_answer_reaches_the_browser(client: TestClient) -> None:
    message = {"id": "1", "role": "user", "content": "Hi"}
    body = {
        "threadId": "thread",
        "runId": "run",
        "messages": [message],
        "state": {},
        "tools": [],
        "context": [],
        "forwardedProps": {},
    }

    reply = client.post("/api/copilotkit/agent/orders/run", json=body)

    lines = [line for line in reply.text.splitlines() if line.startswith("data: ")]
    events = [json.loads(line.removeprefix("data: ")) for line in lines]
    assert "".join(event.get("delta", "") for event in events) == "Hello"
```

The chat streams, so `FunctionModel` needs a `stream_function` here.

The [tests of the example](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/copilotkit-chat/tests/test_chat.py)
also cover approvals, cards, surfaces and stored threads.
