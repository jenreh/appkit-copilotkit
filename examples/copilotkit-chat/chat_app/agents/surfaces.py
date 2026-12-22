"""An agent that draws A2UI surfaces.

The surface appears while the model still writes it. A click comes back to the agent,
which then changes only the data of the surface.
"""

from typing import Final

from pydantic_ai import Agent
from pydantic_ai.models import Model

from appkit_copilotkit.a2ui_surfaces import RENDER_TOOL, UPDATE_TOOL
from appkit_copilotkit.a2ui_tools import a2ui_toolset
from appkit_copilotkit.backend.runtime import AgentRegistration

AGENT_ID: Final = "surfaces"


def registration(model: Model) -> AgentRegistration:
    agent: Agent[None, str] = Agent(
        model,
        name=AGENT_ID,
        instructions=(
            f"Answer with a surface from {RENDER_TOOL} whenever one can show the "
            "answer. Call invented numbers example data. When the user clicks, "
            f"change the same surface with {UPDATE_TOOL}."
        ),
        toolsets=[a2ui_toolset()],
    )
    return AgentRegistration(
        agent_id=AGENT_ID,
        agent=agent,
        description="Draws maps, dashboards and forms",
        # The runtime streams the surfaces and checks the clicks.
        a2ui=True,
    )
