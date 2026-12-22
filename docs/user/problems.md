# Problems

## The chat

| You see | Reason and solution |
| --- | --- |
| No answer and no message | The run failed, but the page doesn't show errors. Add `ck.run_events(on_run_error=...)`, and look at the log of the server |
| "The run failed." | The browser gets only this text. The log of the server has the real error, for example 401 for a wrong key |
| "The limit of requests to the model is reached." | The provider answers with 429. For OpenRouter, see [The free models are used up](#the-free-models-are-used-up) |
| "The model is overloaded." | The provider answers with 503 or 529. Try again, or use another model |
| Error 401 `not_authenticated` | Nobody is signed in. The runtime works only on pages behind a login |
| Error 403 `origin_refused` | The address in the browser is not `server_url` and `server_port` of `authentication`. Often Reflex took another port, because 3000 was in use. Set `frontend_port`, then Reflex stops instead |
| Error 403 `Thread access denied` | The conversation belongs to another user |
| `Agent not found` | No agent is registered under the `agent_id` of the page |
| `ck.chat()` is not visible | The element around it has no height |
| The messages are gone after a restart | The default store is `memory`. Use [`database`](threads.md#create-the-tables) |
| The messages are gone after a reload | The page uses a new `thread_id` each time. [Keep it in your state](threads.md#keep-the-conversation-of-a-page) |

## Tools and shared state

| You see | Reason and solution |
| --- | --- |
| The agent waits and then reports a timeout | The handler of a browser tool returned neither `resolve_tool_call` nor `reject_tool_call` |
| The agent changes the data, but the page does not | The tool returned a text. Return `with_state_snapshot(text, ctx.deps.state)` |
| `ctx.deps` is `None` | The registration has no `deps_factory` |
| The agent clears data without asking | An approval only guides the model. [Check the rights in the tool](tools.md#approvals) |

## Cards and surfaces

| You see | Reason and solution |
| --- | --- |
| `CardError` | The card contains a state variable, `rx.cond` or an event handler. Compute the values before |
| A surface never appears in the chat | One of three switches is missing: the tools on the agent, `a2ui=True` on the registration, `a2ui=True` on `ck(...)` |
| A surface on a page stays empty | The `surface_id` of `a2ui_surface` is not the one in the messages |
| A click on a surface does nothing | `action_url` is missing or has no `api_url`. See [Answer clicks](surfaces.md#answer-clicks) |
| "Surface already exists" in the browser console | The surface was created twice. Send `deleteSurface` before you draw it again |
| Vite can't find `maplibre-gl` | A bug in version 0.5.0. Update, or use `mn.map` on any page |

## The free models are used up

OpenRouter counts the requests to all free models together, per key and day. One message can need
several requests, because the model is asked again after each tool. When the limit is reached, the
log shows `429` and `free-models-per-day`. You can:

- Wait until midnight UTC. Then the limit counts again.
- [Buy credits](https://openrouter.ai/settings/credits). According to OpenRouter, 10 credits raise
  the limit to 1000 free requests per day.
- Use a model that is not free, or [another provider](../examples/copilotkit-chat.md#use-another-model).

## Free models make mistakes

Free models are often busy, and some use tools badly. If an agent ignores its tools:

- Try the same question again. The free router chooses another model.
- Set a fixed model under `chat`, for example `openai:gpt-5-mini`, and install its extra.
- Say in the instructions when the agent should use which tool.
