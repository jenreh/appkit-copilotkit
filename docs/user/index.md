# Choose your package

| Your app | Package | Python | Start here |
| --- | --- | --- | --- |
| Has a chat with an agent | `appkit-copilotkit`, which brings `appkit-a2ui` along | 3.14 or newer | [Build a chat](chat.md) |
| Shows A2UI surfaces, but has no chat | `appkit-a2ui` | 3.13 or newer | [Draw surfaces](surfaces.md) |
| Is an MCP server whose tools have a user interface | `appkit-a2ui[fastmcp]` | 3.13 or newer | [Surfaces from MCP tools](mcp.md) |

If you want to look first, [start an example](../examples/index.md). It takes one command.

## Three ways to answer with more than text

An agent in a chat has three ways to show something:

| Way | Who designs it | Use it for |
| --- | --- | --- |
| [Card from Python](cards.md) | You | Answers that always look the same, such as an order or the sales |
| [Card from the model](cards.md#let-the-model-design-cards) | The model, with any `mn.*` component | A chart or a form that you can't plan |
| [A2UI surface](surfaces.md) | The model, with 33 components | Dashboards, forms and maps that appear while the model writes, and change after a click |

A card is locked after a click on one of its buttons. A surface stays usable, and the agent
changes its data. A surface can also come from an MCP server or stand on a page without a chat.

## Words in this documentation

| Word | Meaning |
| --- | --- |
| Agent | An `Agent` of [pydantic-ai](https://ai.pydantic.dev): instructions, a model and tools |
| Runtime | The FastAPI router that runs your agents and streams their answers to the browser |
| Provider | `ck(...)`. It connects everything inside it with the runtime |
| Thread | One conversation. It has an id and belongs to one user |
| Run | The work on one message, from the question to the last tool and the answer |
| Card | A part of an answer made of Mantine components |
| Surface | A user interface described in A2UI |
| Catalog | The list of components that a surface may use |
