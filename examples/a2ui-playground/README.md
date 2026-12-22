# A2UI example

A Reflex app with two pages. It needs no login, no database and no model.

- **Express**: an editor for A2UI Express, the language in which models write surfaces. The
  surface appears bit by bit, as if a model was writing it.
- **MCP tool**: the surface of a tool from an MCP server. A click goes back to the server,
  which answers with new data.

[The documentation](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/examples/a2ui-playground.md)
has things to try and explains how the app is built.

## Start the app

From the root of the repository:

```sh
task example:a2ui
```

Or without Task, in this folder:

```sh
uv run reflex run
```

Open <http://localhost:3001>. If the port is in use, choose another one with
`task example:a2ui PORT=3100`.

The MCP server also runs alone, for example for another client:

```sh
uv run python -m playground.mcp_server
```

## Run the tests

```sh
uv run pytest
```
