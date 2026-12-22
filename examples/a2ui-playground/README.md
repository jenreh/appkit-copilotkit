# A2UI example

A Reflex app with two pages. It needs no login, no database and no model.

- **Express**: an editor for A2UI Express, the language in which models write surfaces. The
  surface appears bit by bit, as if a model was writing it. Try the dashboard, the map and
  the form, and change them.
- **MCP tool**: the surface of a tool from an MCP server. A click goes back to the server,
  which answers with new data.

[The documentation](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/examples/a2ui-playground.md)
explains how the app is built.

## Start the app

```sh
cd examples/a2ui-playground
uv run reflex run
```

Open <http://localhost:3000>.

The MCP server also runs alone, for example for another client:

```sh
uv run python -m playground.mcp_server
```

## Run the tests

```sh
uv run pytest
```
