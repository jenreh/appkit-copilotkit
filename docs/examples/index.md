# Examples

| Example | Package | Needs |
| --- | --- | --- |
| [CopilotKit chat](copilotkit-chat.md) | `appkit-copilotkit` | A free key from OpenRouter |
| [A2UI playground](a2ui-playground.md) | `appkit-a2ui` | Nothing |

Both use the packages of this repository. To copy one into your own project, remove the section
`[tool.uv.sources]` from its `pyproject.toml`. Then uv installs the packages from PyPI.

More pages are in [appkit](https://github.com/jenreh/appkit), for example a route planner whose
agent draws on a map.
