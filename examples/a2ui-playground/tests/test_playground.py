"""The specs, the clicks and the MCP tool, without a browser."""

import json
import time
from typing import Any

import pytest
from fastapi.testclient import TestClient
from fastmcp import Client

from appkit_a2ui.actions import A2uiAction
from appkit_a2ui.validation import A2uiSpecError
from playground.actions import answer
from playground.api import ACTION_PATH, api
from playground.mcp_host import call_tool
from playground.mcp_server import SURFACE_ID as MCP_SURFACE_ID
from playground.mcp_server import mcp
from playground.specs import DASHBOARD, SPECS
from playground.states import SURFACE_ID, stream_surface


def click(name: str, surface_id: str = SURFACE_ID, **context: Any) -> dict[str, Any]:
    """The data that the answer to a click changes, by path."""
    payload = {
        "name": name,
        "surfaceId": surface_id,
        "sourceComponentId": "button",
        "timestamp": "2026-01-01T00:00:00Z",
        "context": context,
    }
    response = TestClient(api).post(
        ACTION_PATH, json={"kind": "action", "payload": payload}
    )
    assert response.status_code == 200
    updates = [message["updateDataModel"] for message in response.json()["messages"]]
    return {update["path"]: update["value"] for update in updates}


def component_count(messages: str) -> int:
    return sum(
        len(message["updateComponents"]["components"])
        for message in json.loads(messages)
        if "updateComponents" in message
    )


@pytest.mark.parametrize("name", SPECS)
def test_each_spec_builds_up_step_by_step(name: str) -> None:
    counts = [component_count(messages) for messages in stream_surface(SPECS[name])]
    assert len(set(counts)) > 3
    assert counts == sorted(counts)


def test_each_step_replaces_the_surface() -> None:
    for messages in stream_surface(DASHBOARD):
        kinds = [next(k for k in m if k != "version") for m in json.loads(messages)]
        assert kinds[:2] == ["deleteSurface", "createSurface"]


def test_a_wrong_spec_says_what_is_wrong() -> None:
    with pytest.raises(A2uiSpecError, match="Nonsense"):
        list(stream_surface("root = Nonsense()\n"))


def test_a_click_selects_a_place() -> None:
    changes = click("select_place", id="museum")
    assert changes["/selected"] == "museum"
    assert "Museum Island" in changes["/detail"]


def test_the_form_marks_wrong_values() -> None:
    errors = click("sign_up", form={"name": "", "email": "ada"})["/errors"]
    assert all(errors.values())


def test_the_form_accepts_correct_values() -> None:
    changes = click("sign_up", form={"name": "Ada", "email": "ada@example.com"})
    assert not any(changes["/errors"].values())
    assert "Ada" in changes["/status"]


def test_a_form_without_values_is_refused() -> None:
    assert all(click("sign_up", form="broken")["/errors"].values())


@pytest.mark.parametrize(
    ("email", "valid"),
    [
        ("ada@mail.example.com", True),
        ("ada@example", False),
        ("ada@.com", False),
        ("ada@example.", False),
        ("ada@exam ple.com", False),
        ("ada@example.com@", False),
    ],
)
def test_the_form_checks_the_email_address(email: str, valid: bool) -> None:
    errors = click("sign_up", form={"name": "Ada", "email": email})["/errors"]
    assert (not errors["email"]) is valid


def test_a_long_wrong_email_address_is_refused_quickly() -> None:
    form = {"name": "Ada", "email": "a@" + "!." * 30_000 + "@"}
    # Without validation, because the size limit of an action hides slow checks.
    action = A2uiAction.model_construct(
        name="sign_up", surface_id=SURFACE_ID, context={"form": form}
    )
    start = time.perf_counter()
    messages = answer(action)
    assert time.perf_counter() - start < 1
    assert messages[0]["updateDataModel"]["value"]["email"]


async def test_the_mcp_tool_brings_its_layout_and_data() -> None:
    surface_id, messages = await call_tool("service_status")
    assert surface_id == MCP_SURFACE_ID
    assert component_count(json.dumps(messages)) == 5
    assert messages[-1]["updateDataModel"]["value"]["title"] == "Services"


def test_a_click_reaches_the_mcp_server() -> None:
    changes = click("restart", MCP_SURFACE_ID, service="Search")
    assert changes["/note"] == "Search was restarted."


async def test_a_client_without_a2ui_gets_text() -> None:
    async with Client(mcp) as client:
        result = await client.call_tool("service_status")
    assert "Website" in result.content[0].text
