# Cards

A card is an answer with charts, tables or inputs.

![A bar chart with the sales of the year inside an answer](../images/chat-cards.jpg)

## Write a card in Python

A tool builds the card from `mn.*` components and returns it with `card_payload`:

```python
import appkit_mantine as mn
from appkit_copilotkit import CardRenderSpec, card_payload


@agent.tool_plain
def show_sales() -> dict[str, Any]:
    """Show the sales as a card."""
    card = mn.card(
        mn.title("Sales", order=4),
        mn.bar_chart(
            data=[{"quarter": "Q1", "sales": 320}, {"quarter": "Q2", "sales": 410}],
            data_key="quarter",
            series=[{"name": "sales", "color": "blue.6"}],
            h=220,
        ),
        with_border=True,
        padding="md",
    )
    return card_payload(card, summary="Q1: 320, Q2: 410")
```

The page names the tools whose results are cards:

```python
ck(ck.card_renderers([CardRenderSpec(name="show_sales")]), ck.sidebar())
```

A card is data, so it can't contain state variables, `rx.cond` or event handlers. Compute the
values before. The model reads the `summary`.

## Buttons and forms

A button in a card can send a message to the agent:

```python
from appkit_copilotkit import card_action

mn.text_input(name="name", label="Name", required=True)
mn.button("Book", custom_attrs=card_action("submit", "Table booking"))
mn.button("No, thanks", custom_attrs=card_action("message", "Not now."))
```

`submit` sends all inputs of the card that have a `name`:

```text
Table booking:
- Name: Ada
```

`message` sends the text. After a click the card is locked.

## Let the model design cards

```python
from appkit_copilotkit import GENERATIVE_UI_TOOL, generative_ui_toolset

agent = Agent(model, toolsets=[generative_ui_toolset()])
ck(ck.card_renderers([CardRenderSpec(name=GENERATIVE_UI_TOOL)]), ck.sidebar())
```

The model describes the card as JSON. The server builds it with the real components. If
something is wrong, the model gets the exact error and tries again.

For an agent from the settings, set `generative_ui: true`.
