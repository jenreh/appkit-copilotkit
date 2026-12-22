"""The agents behind the real routes. Only the login is replaced."""

import json
from typing import Any

import pytest
from _scripts_support import (
    BOOKING,
    PARTY,
    cards_script,
    scripted_model,
    surfaces_script,
    todos_script,
)
from fastapi import FastAPI
from httpx2 import ASGITransport, AsyncClient

from appkit_auth.fastapi import require_session
from appkit_auth.users import User
from appkit_auth.wiring import get_user_service
from appkit_copilotkit.backend.runtime import (
    AgentRegistry,
    SqlConversationStore,
    a2ui_stream,
    create_copilotkit_router,
)
from chat_app.agents import cards, surfaces, todos
from chat_app.database import create_chat_tables
from chat_app.model import chat_model
from chat_app.seed import DEMO_EMAIL, seed

SCRIPTS = {todos: todos_script, cards: cards_script, surfaces: surfaces_script}
PREFIX = "/api/copilotkit"
CONFIRM = {"name": todos.CONFIRM_CLEAR, "description": "", "parameters": {}}

Events = list[dict[str, Any]]


def create_app(store: SqlConversationStore | None = None) -> FastAPI:
    registry = AgentRegistry()
    for agent, script in SCRIPTS.items():
        registry.register(agent.registration(scripted_model(script)))
    app = FastAPI()
    app.include_router(
        create_copilotkit_router(registry, prefix=PREFIX, conversation_store=store)
    )
    app.dependency_overrides[require_session] = lambda: User(id=1, is_verified=True)
    return app


async def post(app: FastAPI, path: str, body: dict[str, Any]) -> Events:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post(f"{PREFIX}/agent/{path}", json=body)
    assert response.status_code == 200
    lines = response.text.splitlines()
    return [
        json.loads(line.removeprefix("data: "))
        for line in lines
        if line.startswith("data: ")
    ]


def body(*messages: dict[str, Any], **values: Any) -> dict[str, Any]:
    return {
        "threadId": "thread-1",
        "runId": "run-1",
        "state": {},
        "tools": [],
        "context": [],
        "forwardedProps": {},
        "messages": list(messages),
        **values,
    }


def user(text: str) -> dict[str, Any]:
    return {"id": f"user-{text}", "role": "user", "content": text}


async def ask(agent_id: str, text: str, **values: Any) -> Events:
    return await post(create_app(), f"{agent_id}/run", body(user(text), **values))


def last_state(events: Events) -> list[dict[str, Any]]:
    snapshots = [e["snapshot"] for e in events if e["type"] == "STATE_SNAPSHOT"]
    return snapshots[-1]["todos"]


def called(events: Events) -> list[str]:
    return [e["toolCallName"] for e in events if e["type"] == "TOOL_CALL_START"]


def answer(events: Events) -> str:
    return "".join(e["delta"] for e in events if e["type"] == "TEXT_MESSAGE_CONTENT")


async def test_the_agent_fills_the_shared_list() -> None:
    events = await ask(todos.AGENT_ID, "Plan a party")
    assert [todo["text"] for todo in last_state(events)] == list(PARTY)


async def test_the_agent_sees_what_the_page_changed() -> None:
    state = {"todos": [{"text": "Buy milk", "done": False}]}
    events = await ask(todos.AGENT_ID, "done 1", state=state)
    assert last_state(events) == [{"text": "Buy milk", "done": True}]


@pytest.mark.parametrize(
    ("choice", "tools"), [("approved", ["clear_todos"]), ("rejected", [])]
)
async def test_the_list_is_cleared_only_after_approval(
    choice: str, tools: list[str]
) -> None:
    events = await ask(todos.AGENT_ID, "Clear the list", tools=[CONFIRM])
    assert called(events) == [todos.CONFIRM_CLEAR]
    call_id = next(e["toolCallId"] for e in events if e["type"] == "TOOL_CALL_START")
    function = {"name": todos.CONFIRM_CLEAR, "arguments": "{}"}
    call = {"id": call_id, "type": "function", "function": function}
    messages = (
        user("Clear the list"),
        {"id": "call", "role": "assistant", "toolCalls": [call]},
        {"id": "result", "role": "tool", "toolCallId": call_id, "content": choice},
    )
    events = await post(
        create_app(), f"{todos.AGENT_ID}/run", body(*messages, tools=[CONFIRM])
    )
    assert called(events) == tools


@pytest.mark.parametrize("text", ["Show the sales", "Book a table"])
async def test_the_answer_is_a_card(text: str) -> None:
    events = await ask(cards.AGENT_ID, text)
    result = next(e["content"] for e in events if e["type"] == "TOOL_CALL_RESULT")
    assert json.loads(result)["appkit_card"] == 1


async def test_a_submitted_form_gets_an_answer() -> None:
    events = await ask(cards.AGENT_ID, f"{BOOKING}:\n- Name: Ada\n- People: 2")
    assert "booked" in answer(events)


async def test_the_surface_builds_up_while_it_is_written(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Otherwise the number of steps depends on the speed of the computer.
    monkeypatch.setattr(a2ui_stream, "MIN_INTERVAL_S", 0)
    events = await ask(surfaces.AGENT_ID, "Plan a trip to Berlin")
    drawn = [e for e in events if e["type"] == "ACTIVITY_SNAPSHOT"]
    assert len(drawn) > 3
    assert "Click a place" in answer(events)


def test_the_model_is_the_free_router_of_openrouter() -> None:
    model = chat_model()
    assert (model.system, model.model_name) == ("openrouter", "openrouter/free")


async def test_the_database_keeps_the_conversation(database: None) -> None:
    await create_chat_tables()
    app = create_app(SqlConversationStore())
    await post(app, f"{cards.AGENT_ID}/run", body(user("Show the sales")))
    events = await post(app, f"{cards.AGENT_ID}/connect", body())
    messages = next(e["messages"] for e in events if e["type"] == "MESSAGES_SNAPSHOT")
    assert messages[0]["content"] == "Show the sales"


async def test_the_seed_can_run_again(database: None) -> None:
    await seed("Only-for-tests-1")
    await seed("Only-for-tests-2")
    assert await get_user_service().find_by_email(DEMO_EMAIL) is not None
