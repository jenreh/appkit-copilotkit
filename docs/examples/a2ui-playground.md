# A2UI playground

An app without a login, a database or a model. How to start it is in the
[README](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/a2ui-playground/README.md).

## The page "Express"

The left side has the text of a surface, the right side shows it. The app cuts the text into
pieces and feeds them to a `SurfaceStream`, so you see what a user sees while a model writes.
Change something and press "Draw". If the text is wrong, you see the message that a model would
get.

- **Dashboard**: numbers, charts and a table
- **Map**: click a marker or a button. The server answers with new data
- **Form**: press "Sign up" without a name. The server answers with errors for the fields

## The page "MCP tool"

The surface comes from the tool `service_status` of an MCP server in the same app. "Restart
search" goes from the browser to the app, then to the tool `a2ui_action` of the server, and the
answer changes the table.

## The files

| File | Contains |
| --- | --- |
| `playground/specs.py` | The three surfaces |
| `playground/states.py` | Draws them step by step |
| `playground/actions.py` | Answers the clicks |
| `playground/api.py` | The route for the clicks |
| `playground/mcp_server.py` | An MCP server with a surface |
| `playground/mcp_host.py` | What a client has to do to show it |
| `playground/playground.py` | The pages |
