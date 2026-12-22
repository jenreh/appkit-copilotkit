"""Models that follow a script, so the tests need no key and always get the same answers.

A script looks at the message and at the results of the tools so far. It returns the next
tool call, or the text of the answer.
"""

import json
import re
from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass, field
from typing import Any, Final

from pydantic_ai.messages import (
    ModelMessage,
    ModelRequest,
    ToolReturnPart,
    UserPromptPart,
)
from pydantic_ai.models import Model
from pydantic_ai.models.function import AgentInfo, DeltaToolCall, FunctionModel

from appkit_a2ui.constants import A2UI_ACTION_MESSAGE_PREFIX, APPKIT_MANTINE_CATALOG_ID
from appkit_copilotkit import GENERATIVE_UI_TOOL
from appkit_copilotkit.a2ui_surfaces import RENDER_TOOL, UPDATE_TOOL
from chat_app.agents import cards, todos

CHUNK_CHARS: Final = 14
PARTY: Final = ("Invite the guests", "Bake a cake", "Choose the music")
BOOKING: Final = "Table booking"
FORM: Final[dict[str, Any]] = {
    "type": "card",
    "props": {"with_border": True, "padding": "md", "radius": "md"},
    "children": [
        {"type": "title", "props": {"order": 4}, "children": ["Book a table"]},
        {
            "type": "stack",
            "props": {"mt": "sm"},
            "children": [
                {
                    "type": "text_input",
                    "props": {"name": "name", "label": "Name", "required": True},
                },
                {
                    "type": "number_input",
                    "props": {
                        "name": "people",
                        "label": "People",
                        "min": 1,
                        "max": 12,
                        "default_value": 2,
                    },
                },
                {
                    "type": "button",
                    "children": ["Book"],
                    "action": {"kind": "submit", "message": BOOKING},
                },
            ],
        },
    ],
}
SURFACE_ID: Final = "trip"
DETAILS: Final = {
    "gate": "Brandenburg Gate: built in 1791.",
    "museum": "Museum Island: five museums. Plan half a day.",
}
TRIP: Final = """\
root = Stack([title, kpis, map, detail, stops])
title = Title("Berlin in a day", 2)
kpis = SimpleGrid([distance, time], 2)
distance = Stat("Distance", "2.1 km")
time = Stat("Walking time", "28 min")
$/places = [{id: "gate", lat: 52.5163, lng: 13.3777, label: "Brandenburg Gate"}, \
{id: "museum", lat: 52.5169, lng: 13.4019, label: "Museum Island"}]
$/selected = ""
$/detail = "Click a marker or a button."
map = Map($/places, _, _, _, $/selected, 320, \
Event("select_place", {id: $/selected}))
detail = Alert($/detail, "Selected place", "blue", "map-pin")
stops = Group([gate, museum])
gate = Button("Brandenburg Gate", Event("select_place", {id: "gate"}), "light")
museum = Button("Museum Island", Event("select_place", {id: "museum"}), "light")
"""


@dataclass(frozen=True)
class Call:
    """A tool call of the script."""

    tool: str
    args: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Turn:
    """The last message of the user, and what the tools have returned since."""

    prompt: str
    results: tuple[ToolReturnPart, ...] = ()

    @property
    def words(self) -> str:
        return self.prompt.lower()


Script = Callable[[Turn], Call | str]


def scripted_model(script: Script) -> Model:
    async def stream(
        messages: list[ModelMessage], _info: AgentInfo
    ) -> AsyncIterator[str | dict[int, DeltaToolCall]]:
        step = script(current_turn(messages))
        if isinstance(step, str):
            for piece in _pieces(step):
                yield piece
            return
        # A real model also writes the arguments bit by bit, so surfaces build up.
        yield {0: DeltaToolCall(name=step.tool, json_args="")}
        for piece in _pieces(json.dumps(step.args)):
            yield {0: DeltaToolCall(json_args=piece)}

    return FunctionModel(stream_function=stream)


def current_turn(messages: list[ModelMessage]) -> Turn:
    results: list[ToolReturnPart] = []
    for message in reversed(messages):
        if not isinstance(message, ModelRequest):
            continue
        for part in reversed(message.parts):
            if isinstance(part, ToolReturnPart):
                results.insert(0, part)
            elif isinstance(part, UserPromptPart) and isinstance(part.content, str):
                return Turn(part.content, tuple(results))
    return Turn("", tuple(results))


def _pieces(text: str) -> list[str]:
    return [text[i : i + CHUNK_CHARS] for i in range(0, len(text), CHUNK_CHARS)]


def todos_script(turn: Turn) -> Call | str:
    done = len(turn.results)
    if "party" in turn.words and done < len(PARTY):
        return Call("add_todo", {"text": PARTY[done]})
    if done:
        last = turn.results[-1]
        if last.tool_name != todos.CONFIRM_CLEAR:
            return "Done."
        approved = todos.APPROVED in last.model_response_str()
        return Call("clear_todos") if approved else "I kept your todos."
    if "color" in turn.words:
        color = next((color for color in todos.COLORS if color in turn.words), "teal")
        return Call(todos.SET_COLOR, {"color": color})
    if "clear" in turn.words:
        return Call(todos.CONFIRM_CLEAR, {"message": "Remove all todos?"})
    if found := re.search(r"\b(?:done|complete)\D*(\d+)", turn.words):
        return Call("complete_todo", {"number": int(found[1])})
    if found := re.match(r"add\s+(.+)", turn.prompt.strip(), re.IGNORECASE):
        return Call("add_todo", {"text": found[1]})
    return "I manage your todos."


def cards_script(turn: Turn) -> Call | str:
    if turn.results:
        return "Here is your card."
    if turn.prompt.startswith(BOOKING):
        return "Thank you, this would now be booked. It is only an example."
    if "sales" in turn.words or "chart" in turn.words:
        return Call(cards.SHOW_SALES)
    if "form" in turn.words or "book" in turn.words:
        args = {"spec": FORM, "summary": "Form to book a table"}
        return Call(GENERATIVE_UI_TOOL, args)
    return "I show cards."


def surfaces_script(turn: Turn) -> Call | str:
    done = len(turn.results)
    if turn.prompt.startswith(A2UI_ACTION_MESSAGE_PREFIX):
        action = json.loads(turn.prompt.removeprefix(A2UI_ACTION_MESSAGE_PREFIX))
        updates = _answer(action)
        return updates[done] if done < len(updates) else "The surface shows the place."
    if done:
        return "Click a place to see more."
    if any(word in turn.words for word in ("berlin", "map", "trip")):
        args = {
            "surface_id": SURFACE_ID,
            "catalog_id": APPKIT_MANTINE_CATALOG_ID,
            "spec": TRIP,
        }
        return Call(RENDER_TOOL, args)
    return "I draw surfaces."


def _answer(action: dict[str, Any]) -> list[Call]:
    place = str((action.get("context") or {}).get("id", ""))
    changes = {"/selected": place, "/detail": DETAILS.get(place, "Unknown place.")}
    return [
        Call(UPDATE_TOOL, {"surface_id": SURFACE_ID, "path": path, "value": value})
        for path, value in changes.items()
    ]
