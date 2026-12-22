# CopilotKit chat

An app with a login and three pages, each with its own agent. All agents use the free router of
OpenRouter. How to start it is in the
[README](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/copilotkit-chat/README.md).

## Try it

| Page | Say | What happens |
| --- | --- | --- |
| Todos | "Plan a party" | The agent fills the list on the page |
| Todos | "Color grape" | The agent calls a tool in your browser |
| Todos | "Clear the list" | The agent asks, and you approve or reject |
| Cards | "Show the sales" | A card from Python with a chart |
| Cards | "Book a table" | The model designs a form. Your input goes back to it |
| Surfaces | "Plan a trip to Berlin" | A surface appears while the model writes it. Click on something |

Reload a page: the conversation is still there as long as the tab is open, because the
messages are in the database and the tab keeps the id.

## The files

| File | Contains |
| --- | --- |
| `configuration/config.yaml` | The settings, also the model |
| `chat_app/configuration.py` | Loads the settings |
| `chat_app/model.py` | Creates the model from the settings |
| `chat_app/agents/` | One file per agent |
| `chat_app/states.py` | The states: the thread, the todo list and the tool in the browser |
| `chat_app/pages.py` | The pages, and what each chat can do |
| `chat_app/database.py` | Creates the tables for the conversations |
| `chat_app/chat_app.py` | Registers the agents and mounts the runtime |
| `tests/_scripts_support.py` | Replaces the model in the tests |

## Use another model

Change `chat` in `configuration/config.yaml`:

```yaml
app:
  chat:
    model: openai:gpt-5-mini
    api_key: secret:openai-api-key
```

Install the extra of the provider, for example `uv add "pydantic-ai-slim[openai]"`.

## Test an agent

`tests/test_chat.py` sends messages to the real routes and reads the events. A script takes the
place of the model, so the tests are fast and always get the same answers.
