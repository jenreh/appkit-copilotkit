"""The states of the pages."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Final
from uuid import uuid4

import reflex as rx
from reflex.event import EventSpec

from appkit_copilotkit import reject_tool_call, resolve_tool_call, tool_call_expired
from chat_app.agents.todos import COLORS, SET_COLOR

# The code says what happened. `config.yaml` uses the free models of OpenRouter, so the texts
# say what to do there.
RUN_ERRORS: Final[Mapping[str, str]] = MappingProxyType(
    {
        "model_rate_limited": (
            "OpenRouter accepts no more free requests today. The limit counts again from "
            "midnight UTC. With credits you get more: "
            "https://openrouter.ai/settings/credits. Or set another model in config.yaml."
        ),
        "run_failed": "The agent failed. The terminal of the app shows the reason.",
    }
)


def run_error_text(info: Mapping[str, Any]) -> str:
    """What the page says when an agent fails."""
    message = str(info.get("message") or "The agent failed.")
    return RUN_ERRORS.get(str(info.get("code")), message)


class ThreadState(rx.State):
    """Which conversation the chats show.

    The server keeps each conversation under its id. A page that is opened again with the
    same id shows the messages again.
    """

    session_key: str = ""
    is_new: bool = False

    @rx.event
    def open_thread(self) -> None:
        if not self.session_key:
            self.new_conversation()

    @rx.event
    def new_conversation(self) -> None:
        self.session_key = uuid4().hex
        self.is_new = True

    @rx.event
    def show_run_error(self, info: dict[str, Any]) -> EventSpec:
        return rx.toast.error(run_error_text(info), duration=20_000, close_button=True)


class TodosState(rx.State):
    """The todo list, which the page and the agent both change."""

    todos: list[dict[str, Any]] = []
    color: str = "blue"

    @rx.var
    def shared(self) -> dict[str, Any]:
        """What the agent gets with each message."""
        return {"todos": self.todos}

    @rx.event
    def receive(self, state: dict[str, Any]) -> None:
        """The agent changed the list."""
        todos = state.get("todos", [])
        self.todos = [dict(todo) for todo in todos if isinstance(todo, dict)]

    @rx.event
    def toggle(self, index: int) -> None:
        if 0 <= index < len(self.todos):
            todos = [dict(todo) for todo in self.todos]
            todos[index]["done"] = not todos[index].get("done", False)
            self.todos = todos

    @rx.event
    def run_tool(
        self,
        tool_call_id: str,
        name: str,
        args: dict[str, Any],
        deadline_ms: float | None = None,
    ) -> EventSpec | None:
        """The agent called a tool of this page. Each call needs an answer."""
        if tool_call_expired(deadline_ms):
            return None
        color = str(args.get("color", ""))
        if name != SET_COLOR or color not in COLORS:
            return reject_tool_call(tool_call_id, f"Use {SET_COLOR} with {COLORS}")
        self.color = color
        return resolve_tool_call(tool_call_id, {"color": color})
