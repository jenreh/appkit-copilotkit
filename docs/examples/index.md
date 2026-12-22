# Examples

You need [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev). uv installs Python
and all packages. Clone the repository and start an example from its root:

```sh
git clone https://github.com/jenreh/appkit-copilotkit.git
cd appkit-copilotkit
task example:a2ui
```

| Command | Example | Address | You need |
| --- | --- | --- | --- |
| `task example:a2ui` | [A2UI playground](a2ui-playground.md): write surfaces and see them | <http://localhost:3001> | Nothing |
| `task example:chat` | [CopilotKit chat](copilotkit-chat.md): three agents behind a login | <http://localhost:3000> | A free key from [OpenRouter](https://openrouter.ai/settings/keys) |

The first start takes longer, because Reflex downloads the packages for the browser. Stop an
example with Ctrl+C. Both can run at the same time. In VS Code, the examples are also under
"Tasks: Run Task".

## Use another port

An example stops if its port is in use. Choose another one:

```sh
task example:chat PORT=3100
```

## Without Task

Each README has the commands:
[a2ui-playground](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/a2ui-playground/README.md),
[copilotkit-chat](https://github.com/jenreh/appkit-copilotkit/blob/main/examples/copilotkit-chat/README.md).

## Copy an example

The examples use the packages of this repository. In your own project, remove the section
`[tool.uv.sources]` from `pyproject.toml`. Then uv installs the packages from PyPI.

More pages are in [appkit](https://github.com/jenreh/appkit), for example a route planner whose
agent draws on a map.
