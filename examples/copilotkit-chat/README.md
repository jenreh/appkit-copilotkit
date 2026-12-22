# CopilotKit example

A Reflex app with three pages. On each page you chat with another agent:

- **Todos**: the agent and you change the same list. It asks you before it clears the list,
  and it can change the color of the page.
- **Cards**: the agent answers with a chart and with forms.
- **Surfaces**: the agent draws A2UI surfaces, such as a map, which answer to clicks.

[The documentation](https://github.com/jenreh/appkit-copilotkit/blob/main/docs/examples/copilotkit-chat.md)
explains how the app is built.

## Start the app

The agents use the free router of [OpenRouter](https://openrouter.ai), so you need an account
there, but no money. Create a key at <https://openrouter.ai/settings/keys>.

```sh
cd examples/copilotkit-chat
uv run appkit-auth init-db-key
```

This writes a key for the database into the file `.env`. Add your OpenRouter key to the same
file:

```text
openrouter-api-key=<your key>
```

```sh
uv run python -m chat_app.seed
uv run reflex run
```

> [!NOTE]
> The router chooses another free model for each request. Some are slow, and some make
> mistakes with tools. Try again, or set another model under `chat` in
> `configuration/config.yaml`. Don't write private data into the chats, because the providers
> of free models may store it.

## Sign in

Open <http://localhost:3000> and sign in with these values:

- Email address: `erin@example.com`
- Password: `Demo-Password-1` <!-- betterleaks:allow -->

If the app runs on another port, set `server_port` in `configuration/config.yaml` to it.
Otherwise the chats answer with the error 403.

If a chat says "The run failed.", look at the terminal. The status 401 means that OpenRouter
did not accept your key.

## Run the tests

```sh
uv run pytest
```

The tests need no key. They replace the model with the scripts in `tests/_scripts_support.py`.
