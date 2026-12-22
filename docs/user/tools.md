# Tools and shared state

| The agent should | Use |
| --- | --- |
| Read or change data on the server | A normal tool of pydantic-ai |
| Change the page | [A tool in the browser](#tools-in-the-browser) |
| Ask before it acts | [An approval](#approvals) |
| Work on the same data as the page | [A shared state](#shared-state) |

> [!WARNING]
> A model can call any tool with any arguments. Check in the tool whether the signed-in user
> may do this. Take the user from `deps_factory`, never from an argument.

## Tools in the browser

Describe the tool, and handle the call in a state:

```python
from appkit_copilotkit import (
    FrontendToolSpec,
    reject_tool_call,
    resolve_tool_call,
    tool_call_expired,
)

SET_COLOR = FrontendToolSpec(
    name="set_color",
    description="Change the color of the page.",
    parameters={
        "type": "object",
        "properties": {"color": {"type": "string", "enum": ["blue", "red"]}},
        "required": ["color"],
    },
)


class PageState(rx.State):
    color: str = "blue"

    @rx.event
    def run_tool(
        self,
        tool_call_id: str,
        name: str,
        args: dict[str, Any],
        deadline_ms: float | None = None,
    ) -> EventSpec | None:
        if tool_call_expired(deadline_ms):
            return None
        if args.get("color") not in ("blue", "red"):
            return reject_tool_call(tool_call_id, "Use blue or red")
        self.color = args["color"]
        return resolve_tool_call(tool_call_id, "Done")
```

```python
ck(
    ck.frontend_tools([SET_COLOR], on_tool_call=PageState.run_tool),
    ck.sidebar(),
)
```

Answer every call with `resolve_tool_call` or `reject_tool_call`. The agent waits for the
answer until `tool_timeout_s` is over. A call can arrive too late after a lost connection, so
check `tool_call_expired` first.

## Approvals

```python
from appkit_copilotkit import HitlSpec

CONFIRM = HitlSpec(
    name="confirm_delete",
    description="Ask the user before something is deleted.",
    parameters={"type": "object", "properties": {"message": {"type": "string"}}},
    title="Delete?",
    message_field="message",
)

ck(ck.human_in_the_loop([CONFIRM]), ck.sidebar())
```

The chat shows the question with the buttons "Approve" and "Reject". The agent gets `approved`
or `rejected`. Tell it in the instructions to ask first, and to delete only after `approved`.
You can replace the buttons with `options=[HitlOption(...)]`.

> [!NOTE]
> The question guides the model, but does not stop it. A model can call the delete tool without
> asking. Check the rights of the user in the tool.

## Shared state

The agent and the page work on the same data. Describe the data as a model. A tool changes it
and returns it with `with_state_snapshot`:

```python
class TodoState(BaseModel):
    todos: list[str] = []


agent = Agent(model, deps_type=StateDeps[TodoState])


@agent.tool
def add_todo(ctx: RunContext[StateDeps[TodoState]], text: str) -> ToolReturn:
    """Add a todo."""
    ctx.deps.state.todos.append(text)
    return with_state_snapshot(f"Added {text}", ctx.deps.state)


agents.register(
    AgentRegistration(
        agent_id="todos",
        agent=agent,
        deps_factory=state_deps_factory(TodoState),
    )
)
```

On the page, `ck.agent_state_sync` connects it with your state:

```python
ck.agent_state_sync(
    agent_id="todos",
    state=TodosState.shared,
    on_state_change=TodosState.receive,
)
```

If the agent only has to know what the user sees, use
`ck.agent_context(description="Open note", value=NoteState.text)`.

## Show tool calls

`ck.tool_renderers([ToolRenderSpec(name="add_todo", title="Add a todo")])` shows each call as
a card in the chat. `ck.default_tool_renderer()` does it for all other tools.
