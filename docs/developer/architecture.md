# Architecture

## The packages

| Package | Parts |
| --- | --- |
| `appkit-a2ui` | `catalogs`, `streaming`, `validation`, `prompts`, `actions`: plain Python |
| | `components`: the renderer for Reflex |
| | `fastmcp`: helpers for MCP servers, only with the extra `fastmcp` |
| `appkit-copilotkit` | `components`: the chat for Reflex |
| | `backend/runtime`: the FastAPI router and the runs |
| | `backend/database`: the tables of the conversations |
| | `models`, `bridge`: descriptions of tools, and their answers from the browser |
| | `cards`, `ui_catalog`, `ui_spec`, `ui_tools`: cards |
| | `a2ui_tools`, `a2ui_surfaces`: surfaces in a chat |

## A message from the user

![The chat sends a message to the runtime. The runtime runs the agent and streams the answer.](../diagrams/chat.svg)

1. The browser posts the message to `/agent/<id>/run` in the format of
   [AG-UI](https://docs.ag-ui.com).
2. The router checks the session and whether the thread belongs to the user.
3. `prepare_run` or `deps_factory` decides what this run gets.
4. The agent runs in a task of its own and sends its events to everybody who listens. It goes on
   if the browser disconnects.
5. A tool in the browser ends the run. The browser starts the next one with the result.
6. The store saves the new messages.

## Why it is built this way

- **No Node server.** The runtime speaks the protocol of CopilotKit in Python, so agents run next
  to the data and the login of the app.
- **Descriptions instead of callbacks.** CopilotKit expects JavaScript functions for tools and
  cards. Reflex can't create them, so Python describes the tool and an event handles the call.
- **Cards and surfaces are data.** A model never writes code that the browser runs. The server
  checks everything against a list of components.
- **One catalog.** `catalog.json` is the source for the prompt, the checks and the renderer. They
  can't differ.
- **Two packages.** An MCP server or a page without a chat needs neither CopilotKit nor a login.

## Import rules

import-linter checks them with `task lint` and in CI:

- appkit-a2ui imports neither appkit-copilotkit, nor the login, nor a database.
- Compiling and checking surfaces needs no Reflex.
- No package imports an app or an assistant.
- The runtime does not import the components.

## Stored data

Stored conversations contain the id of the Mantine catalog. It starts with
`https://github.com/jenreh/appkit/a2ui/`, because the package comes from there. It is only a name.
Don't change it, or old surfaces can't be drawn.

appkit creates the tables of the conversations with its own Alembic migration. A changed column
needs a migration in each app.
