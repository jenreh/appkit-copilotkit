# CopilotKit chat

An app with a login and three pages, each with its own agent.

![The page Todos: the agent has added three todos and asks before it clears the list](../images/chat-todos.jpg)

## Start the app

```sh
task example:chat
```

The first start asks for your key from OpenRouter. It is free:
<https://openrouter.ai/settings/keys>. The command writes the key to
`examples/copilotkit-chat/.env`, creates the demo user and starts the app.

Open <http://localhost:3000> and sign in. The login page is in German.

- Email address: `erin@example.com`
- Password: `Demo-Password-1` <!-- betterleaks:allow -->

> [!NOTE]
> The free router chooses another model for each request. Some are slow, and some make mistakes
> with tools. If an answer is wrong, ask again or [use another model](#use-another-model). Don't
> write private data into the chats, because the providers of free models may store it.

> [!IMPORTANT]
> OpenRouter allows only a limited number of free requests per day, and one message can need
> several. When they are used up, the page says so. See
> [The free models are used up](../user/problems.md#the-free-models-are-used-up).

## Things to try

| Page | Say | What happens |
| --- | --- | --- |
| Todos | "Plan a party" | The agent fills the list on the page |
| Todos | "Color grape" | The agent calls a tool in your browser |
| Todos | "Clear the list" | The agent asks, and you approve or reject |
| Cards | "Show the sales" | A card from Python with a chart |
| Cards | "Book a table" | The model designs a form. Your input goes back to it |
| Surfaces | "Plan a trip to Berlin" | A surface appears while the model writes it. Click a place |

Tick a todo yourself, and then ask the agent what is left. It knows, because both work on the
same list. Reload the page, and the conversation is still there. A new
tab starts a new one.

![The page Cards: a bar chart inside an answer](../images/chat-cards.jpg)

![The page Surfaces: a map, a note and two buttons](../images/chat-surfaces.jpg)

The screenshots were made with the scripted answers of the tests. A real model uses other words
and draws other surfaces.

## How it works

| Question | File | Guide |
| --- | --- | --- |
| Where are the tools of an agent? | `chat_app/agents/`, one file per agent | [Build a chat](../user/chat.md#3-write-the-agent) |
| How do the page and the agent share the list? | `chat_app/agents/todos.py` and `TodosState` in `chat_app/states.py` | [Shared state](../user/tools.md#shared-state) |
| How does the agent change the color? | `SET_COLOR` in `chat_app/pages.py`, `run_tool` in `chat_app/states.py` | [Tools in the browser](../user/tools.md#tools-in-the-browser) |
| Who asks before the list is cleared? | `CONFIRM_CLEAR` in `chat_app/pages.py` | [Approvals](../user/tools.md#approvals) |
| How is the chart made? | `chat_app/agents/cards.py` | [Cards](../user/cards.md) |
| How does the surface answer clicks? | `chat_app/agents/surfaces.py` | [Surfaces in a chat](../user/surfaces.md#in-a-chat) |
| Where are the conversations kept? | `chat_app/database.py`, `ThreadState` in `chat_app/states.py` | [Threads](../user/threads.md) |
| How is it all connected? | `chat_app/chat_app.py` | [Write the app](../user/chat.md#4-write-the-app) |

## Use another model

For another model of OpenRouter, take its name from <https://openrouter.ai/models>. Models that are
not free need credits.

```sh
task example:chat MODEL=<name>
```

For another provider, change `chat` in `examples/copilotkit-chat/configuration/config.yaml`, and
add the key to `.env`:

```yaml
app:
  chat:
    model: openai:gpt-5-mini
    api_key: secret:openai-api-key
```

`openai` needs no other package. For other providers, install the extra in the root of the
repository, for example `uv add --dev "pydantic-ai-slim[google]"` for a `google:` model.

## Start again with fresh data

Stop the app, delete `examples/copilotkit-chat/chat.db` and start it again.
