"""The pages of the app. Importing this module registers them."""

from typing import Any, Final

import reflex as rx

import appkit_mantine as mn
from appkit_copilotkit import (
    GENERATIVE_UI_TOOL,
    CardRenderSpec,
    FrontendToolSpec,
    HitlSpec,
    ToolRenderSpec,
)
from appkit_copilotkit import copilotkit as ck
from appkit_user.authentication.templates import authenticated_page
from appkit_user.user_management.pages import create_login_page
from chat_app.agents import cards, surfaces, todos
from chat_app.layout import app_layout, public_layout
from chat_app.states import ThreadState, TodosState

SET_COLOR: Final = FrontendToolSpec(
    name=todos.SET_COLOR,
    description="Change the color of the todo list.",
    parameters={
        "type": "object",
        "properties": {"color": {"type": "string", "enum": list(todos.COLORS)}},
        "required": ["color"],
    },
)
CONFIRM_CLEAR: Final = HitlSpec(
    name=todos.CONFIRM_CLEAR,
    description="Ask the user before all todos are removed.",
    parameters={
        "type": "object",
        "properties": {"message": {"type": "string"}},
        "required": ["message"],
    },
    title="Clear the list?",
    message_field="message",
)
TOOL_CARDS: Final = [
    ToolRenderSpec(name="add_todo", title="Add a todo", arg_fields=["text"]),
    ToolRenderSpec(name="complete_todo", title="Complete a todo"),
    ToolRenderSpec(name="clear_todos", title="Clear the list"),
    ToolRenderSpec(name=todos.SET_COLOR, title="Change the color"),
]

create_login_page(public_layout)


def _chat(
    agent_id: str, *parts: rx.Component, suggestions: list[str], **provider: Any
) -> rx.Component:
    """A chat with one agent. `parts` connect it to the page."""
    return ck.loading_frame(
        ck(
            *parts,
            ck.chat_suggestions(
                suggestions=[{"title": text, "message": text} for text in suggestions],
                agent_id=agent_id,
            ),
            ck.run_events(agent_id=agent_id, on_run_error=ThreadState.show_run_error),
            rx.cond(
                ThreadState.session_key != "",
                mn.box(
                    ck.chat(
                        agent_id=agent_id,
                        thread_id=f"{agent_id}-{ThreadState.session_key}",
                    ),
                    h="calc(100dvh - 180px)",
                ),
            ),
            agent_id=agent_id,
            **provider,
        )
    )


def _header(title: str, text: str) -> rx.Component:
    return mn.group(
        mn.box(mn.title(title, order=2), mn.text(text, c="dimmed")),
        mn.button(
            "New conversation", variant="light", on_click=ThreadState.new_conversation
        ),
        justify="space-between",
        mb="md",
    )


def _todo_list() -> rx.Component:
    return mn.card(
        mn.group(
            mn.title("Todos", order=3),
            mn.badge(TodosState.color, color=TodosState.color),
            justify="space-between",
        ),
        mn.stack(
            rx.foreach(
                TodosState.todos,
                lambda todo, index: mn.checkbox(
                    label=todo["text"].to(str),
                    checked=todo["done"].to(bool),
                    color=TodosState.color,
                    on_change=lambda _: TodosState.toggle(index),
                ),
            ),
            gap="sm",
            mt="md",
        ),
        rx.cond(
            TodosState.todos.length() == 0,
            mn.text("The list is empty. Ask the agent.", c="dimmed", mt="sm"),
        ),
        with_border=True,
        padding="lg",
    )


@authenticated_page(
    route="/", title="Todos", template=app_layout, on_load=ThreadState.open_thread
)
def todos_page() -> rx.Component:
    return mn.box(
        _header("Todos", "The agent and you change the same list."),
        mn.simple_grid(
            _todo_list(),
            _chat(
                todos.AGENT_ID,
                ck.agent_state_sync(
                    agent_id=todos.AGENT_ID,
                    state=TodosState.shared,
                    on_state_change=TodosState.receive,
                ),
                ck.frontend_tools([SET_COLOR], on_tool_call=TodosState.run_tool),
                ck.human_in_the_loop([CONFIRM_CLEAR]),
                ck.tool_renderers(TOOL_CARDS),
                suggestions=["Plan a party", "Color grape", "Clear the list"],
            ),
            cols={"base": 1, "md": 2},
        ),
    )


@authenticated_page(
    route="/cards", title="Cards", template=app_layout, on_load=ThreadState.open_thread
)
def cards_page() -> rx.Component:
    return mn.container(
        _header("Cards", "The agent answers with charts and forms."),
        _chat(
            cards.AGENT_ID,
            ck.card_renderers(
                [
                    CardRenderSpec(name=cards.SHOW_SALES, title="Sales"),
                    CardRenderSpec(name=GENERATIVE_UI_TOOL, title="Card"),
                ],
                agent_id=cards.AGENT_ID,
            ),
            suggestions=["Show the sales", "Book a table"],
        ),
        size="md",
    )


@authenticated_page(
    route="/surfaces",
    title="Surfaces",
    template=app_layout,
    on_load=ThreadState.open_thread,
)
def surfaces_page() -> rx.Component:
    return mn.container(
        _header("Surfaces", "The agent draws A2UI surfaces, which answer to clicks."),
        _chat(
            surfaces.AGENT_ID,
            suggestions=["Plan a trip to Berlin"],
            a2ui=True,
        ),
        size="lg",
    )
