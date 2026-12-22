"""An agent that shares a todo list with the page.

It has tools on the server, which change the list, one tool in the browser, which changes
the color of the page, and one that asks the user for approval.
"""

from typing import Final

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext, ToolReturn
from pydantic_ai.models import Model
from pydantic_ai.ui import StateDeps

from appkit_copilotkit.backend.runtime import (
    AgentRegistration,
    state_deps_factory,
    with_state_snapshot,
)

AGENT_ID: Final = "todos"
COLORS: Final = ("blue", "green", "grape", "orange", "red", "teal")
SET_COLOR: Final = "set_color"
CONFIRM_CLEAR: Final = "confirm_clear"
APPROVED: Final = "approved"


class Todo(BaseModel):
    text: str
    done: bool = False


class TodoState(BaseModel):
    """What the agent and the page share."""

    todos: list[Todo] = []


Context = RunContext[StateDeps[TodoState]]


def add_todo(ctx: Context, text: str) -> ToolReturn:
    """Add a todo to the list."""
    ctx.deps.state.todos.append(Todo(text=text))
    return with_state_snapshot(f"Added '{text}'", ctx.deps.state)


def complete_todo(ctx: Context, number: int) -> ToolReturn:
    """Mark the todo with this number as done. The first one has the number 1."""
    todos = ctx.deps.state.todos
    if not 1 <= number <= len(todos):
        return with_state_snapshot(f"There is no todo {number}", ctx.deps.state)
    todo = todos[number - 1]
    todo.done = True
    return with_state_snapshot(f"Completed '{todo.text}'", ctx.deps.state)


def clear_todos(ctx: Context) -> ToolReturn:
    """Remove all todos. Call it only after the user approved it."""
    ctx.deps.state.todos = []
    return with_state_snapshot("The list is empty", ctx.deps.state)


def current_todos(ctx: Context) -> str:
    """The list for the model, with the changes that the user made on the page."""
    todos = enumerate(ctx.deps.state.todos, start=1)
    lines = [f"{n}. {t.text} ({'done' if t.done else 'open'})" for n, t in todos]
    return "The todo list:\n" + ("\n".join(lines) or "empty")


def registration(model: Model) -> AgentRegistration:
    agent: Agent[StateDeps[TodoState], str] = Agent(
        model,
        name=AGENT_ID,
        deps_type=StateDeps[TodoState],
        instructions=[
            "You manage a todo list on a page. Answer briefly and use the tools. "
            f"Always call {CONFIRM_CLEAR} before clear_todos, and clear the list only "
            f'if the result is "{APPROVED}".',
            current_todos,
        ],
    )
    # One after the other, because all of them change the same list.
    for tool in (add_todo, complete_todo, clear_todos):
        agent.tool(sequential=True)(tool)
    return AgentRegistration(
        agent_id=AGENT_ID,
        agent=agent,
        description="Manages the todo list of the page",
        deps_factory=state_deps_factory(TodoState),
    )
