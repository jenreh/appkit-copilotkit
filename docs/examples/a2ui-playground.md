# A2UI playground

An app without a login, a database or a model.

![The text of a dashboard on the left, and the dashboard on the right](../images/playground-express.jpg)

## Start the app

```sh
task example:a2ui
```

Open <http://localhost:3001>.

## The page "Express"

The left side has the text of a surface, the right side shows it. The app cuts the text into
pieces and feeds them to a `SurfaceStream`, so you see what a user sees while a model writes.

- **Dashboard**: numbers, charts and a table
- **Map**: click a marker or a button. The server answers with new data
- **Form**: press "Sign up" without a name. The server answers with errors for the fields

Try these changes, and press "Draw":

1. Change `"up"` to `"down"` in the line `revenue`. The arrow and its color change.
2. Change `BarChart` to `LineChart`. The arguments stay the same.
3. Remove the line `deals = ...`. You see the message that a model would get.

## The page "MCP tool"

![A table with services, and a button that restarts the search](../images/playground-mcp.jpg)

The surface comes from the tool `service_status` of an MCP server in the same app. "Restart
search" goes from the browser to the app, then to the tool `a2ui_action` of the server, and the
answer changes the table.

## How it works

| Question | File | Guide |
| --- | --- | --- |
| How are the surfaces written? | `playground/specs.py` | [Write A2UI Express](../user/surfaces.md#write-a2ui-express) |
| How do they appear step by step? | `playground/states.py` | [While a model writes](../user/surfaces.md#while-a-model-writes) |
| Who answers a click? | `playground/api.py` and `playground/actions.py` | [Answer clicks](../user/surfaces.md#answer-clicks) |
| How does a tool get a surface? | `playground/mcp_server.py` | [The server](../user/mcp.md#the-server) |
| What does a client have to do? | `playground/mcp_host.py` | [The client](../user/mcp.md#the-client) |
