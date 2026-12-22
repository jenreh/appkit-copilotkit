# CopilotKit example

A Reflex app with a login and three pages. On each page you chat with another agent:

- **Todos**: the agent and you change the same list. It asks you before it clears the list, and
  it can change the color of the page.
- **Cards**: the agent answers with a chart and with forms.
- **Surfaces**: the agent draws A2UI surfaces, such as a map, which answer to clicks.

[The documentation](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/examples/copilotkit-chat.md)
has things to try and explains how the app is built.

## Start the app

From the root of the repository:

```sh
task example:chat
```

Or without Task, in this folder:

```sh
uv run python -m chat_app.prepare
uv run reflex run
```

`prepare` asks for your key from [OpenRouter](https://openrouter.ai/settings/keys), which is
free. It writes the key and a key for the database to `.env`, and creates the demo user. You can
run it again, because it keeps your keys.

## Sign in

Open <http://localhost:3000> and sign in with these values:

- Email address: `erin@example.com`
- Password: `Demo-Password-1` <!-- betterleaks:allow -->

> [!NOTE]
> The router chooses another free model for each request. Some are slow, and some make
> mistakes with tools. Don't write private data into the chats, because the providers of free
> models may store it.

## If something is wrong

- **"The agent failed."**: look at the terminal. The status 401 means that OpenRouter did not
  accept your key. Correct it in `.env`.
- **"OpenRouter accepts no more free requests today."**: the limit counts again from midnight UTC.
  With credits you get more, or use another model of OpenRouter: `task example:chat MODEL=<name>`.
- **The port 3000 is in use**: `task example:chat PORT=3100`. Without Task, also change
  `server_port` in `configuration/config.yaml`, or the chats answer with the error 403.

## Run the tests

```sh
uv run pytest
```

The tests need no key. They replace the model with the scripts in `tests/_scripts_support.py`.
