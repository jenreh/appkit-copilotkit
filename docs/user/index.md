# Choose your package

| Your app | Package | Python |
| --- | --- | --- |
| Has a chat with an agent | `appkit-copilotkit`, which brings `appkit-a2ui` along | 3.14 or newer |
| Shows A2UI surfaces, but has no chat | `appkit-a2ui` | 3.13 or newer |
| Is an MCP server whose tools have a user interface | `appkit-a2ui[fastmcp]` | 3.13 or newer |

## Three ways to answer with more than text

An agent in a chat has three ways to show something:

| Way | Who designs it | Use it for |
| --- | --- | --- |
| [Card from Python](cards.md) | You | Answers that always look the same, such as an order or the sales |
| [Card from the model](cards.md#let-the-model-design-cards) | The model, with any `mn.*` component | One-off charts and forms |
| [A2UI surface](surfaces.md) | The model, with 33 components | Dashboards, forms and maps that appear while the model writes, and change after a click |

A card is locked after a click on one of its buttons. A surface stays usable, and the agent
changes its data. A surface can also come from an MCP server or stand on a page without a chat.
