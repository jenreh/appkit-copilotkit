# Settings and threads

## Settings

```yaml
app:
  copilotkit:
    conversation_store: database
    agents:
      default:
        model: openrouter:openrouter/free
        api_key: secret:openrouter-api-key
```

| Setting | Default | Meaning |
| --- | --- | --- |
| `enabled` | `true` | For your app to check. The package itself does not read it |
| `prefix` | `/api/copilotkit` | Path of the runtime |
| `default_agent_id` | `default` | Agent of a `ck(...)` without `agent_id` |
| `tool_timeout_s` | `60` | How long the browser waits for the answer of a tool |
| `keep_alive_s` | `15` | Time between two signs of life while an agent thinks |
| `conversation_store` | `memory` | Where threads are kept: `none`, `memory` or `database` |
| `agents` | empty | Agents that `register_configured_agents` creates |

An agent has these settings:

| Setting | Meaning |
| --- | --- |
| `model` | Name for pydantic-ai, for example `openrouter:openrouter/free` |
| `api_key` | Key of the provider. Without it, the provider reads its environment variable |
| `instructions`, `description`, `display_name` | Texts |
| `generative_ui` | The model may [design cards](cards.md#let-the-model-design-cards) |
| `a2ui` | The model may [draw surfaces](surfaces.md#in-a-chat) |
| `a2ui_catalogs`, `a2ui_format` | Which catalogs it may use, and `express` or `json` |

## Keep the conversation of a page

A chat gets its messages back if it opens with the same `thread_id`:

```python
ck.chat(thread_id=ThreadState.thread_id)
```

Without it, every visit starts a new conversation. A thread belongs to the user who started it.
Another user gets the error 403.

## Create the tables

`conversation_store: database` needs two tables. For a first try, create them at the start:

```python
from contextlib import asynccontextmanager

from appkit_commons.database.entities import Base
from appkit_commons.database.session import get_asyncdb_session
from appkit_copilotkit.backend.database import (
    ConversationEntryEntity,
    ConversationRecordEntity,
)

TABLES = [ConversationEntryEntity.__table__, ConversationRecordEntity.__table__]


@asynccontextmanager
async def create_tables():
    async with get_asyncdb_session() as session:
        connection = await session.connection()
        await connection.run_sync(Base.metadata.create_all, tables=TABLES)
    yield


app.register_lifespan_task(create_tables)
```

If your app uses Alembic, write a migration instead.
[The one of appkit](https://github.com/jenreh/appkit/blob/main/alembic/versions/2026_12_09_add_copilotkit_conversations.py)
is a template.

The messages are encrypted with the `encryption_key` of the database. If you lose the key, you
lose the messages.

## Choose the model per user

`prepare_run` decides about each run: the model, the tools and the limits. It can also refuse a
run.

```python
async def prepare(user: User, run_input: RunAgentInput) -> RunOptions:
    if "chat" not in user.roles:
        raise RunRejectedError("no_access", "You may not use this agent.")
    return RunOptions(model=model_of(user), max_requests=10)


AgentRegistration(agent_id="chat", agent=agent, prepare_run=prepare)
```

## Limits

- The runs are kept in the memory of one process. With several workers, a user has to reach the
  same worker each time.
- A turn may make 50 requests to the model. Change it with `RunOptions.max_requests`.
- There is no route that lists or deletes threads. Use the store in your own code.
