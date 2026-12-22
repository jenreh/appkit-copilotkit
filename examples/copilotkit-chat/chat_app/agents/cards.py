"""An agent that answers with cards.

`show_sales` returns a card that is written in Python. With `render_ui` the model designs
a card itself. A form in a card comes back as the next message of the user.
"""

from typing import Any, Final

from pydantic_ai import Agent
from pydantic_ai.models import Model

import appkit_mantine as mn
from appkit_copilotkit import (
    GENERATIVE_UI_TOOL,
    card_action,
    card_payload,
    generative_ui_toolset,
)
from appkit_copilotkit.backend.runtime import AgentRegistration

AGENT_ID: Final = "cards"
SHOW_SALES: Final = "show_sales"
SALES: Final = {"Q1": 320, "Q2": 410, "Q3": 385, "Q4": 520}


def show_sales() -> dict[str, Any]:
    """Show the sales of the year as a card with a chart."""
    rows = [{"quarter": quarter, "sales": value} for quarter, value in SALES.items()]
    card = mn.card(
        mn.group(
            mn.title("Sales of the year", order=4),
            mn.badge("example data", variant="light"),
            justify="space-between",
        ),
        mn.bar_chart(
            data=rows,
            data_key="quarter",
            series=[{"name": "sales", "color": "blue.6"}],
            h=220,
            mt="md",
        ),
        mn.button(
            "Book a table to celebrate",
            variant="light",
            mt="md",
            custom_attrs=card_action("message", "Build a form to book a table"),
        ),
        with_border=True,
        padding="md",
        radius="md",
    )
    best = max(SALES, key=lambda quarter: SALES[quarter])
    # The model reads only the summary.
    return card_payload(card, summary=f"Sales per quarter: {SALES}. Best: {best}.")


def registration(model: Model) -> AgentRegistration:
    agent: Agent[None, str] = Agent(
        model,
        name=AGENT_ID,
        instructions=(
            f"You answer with cards. Use {SHOW_SALES} for the sales and "
            f"{GENERATIVE_UI_TOOL} for everything else. When the user submits a form, "
            "confirm the values. Nothing is really booked, so do not claim that."
        ),
        toolsets=[generative_ui_toolset()],
    )
    agent.tool_plain(show_sales)
    return AgentRegistration(
        agent_id=AGENT_ID, agent=agent, description="Answers with cards"
    )
