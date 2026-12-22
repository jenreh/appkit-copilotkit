"""The route that the surfaces send their clicks to."""

from typing import Any, Final

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from appkit_a2ui.actions import A2uiAction
from playground.actions import answer
from playground.mcp_host import send_action
from playground.mcp_server import SURFACE_ID as MCP_SURFACE_ID

ACTION_PATH: Final = "/api/a2ui"

api = FastAPI(title="A2UI playground")


class SurfaceEvent(BaseModel):
    """What `a2ui_surface` posts."""

    kind: str
    payload: A2uiAction


@api.post(ACTION_PATH)
async def handle_event(event: SurfaceEvent) -> dict[str, list[dict[str, Any]]]:
    if event.kind != "action":
        raise HTTPException(status_code=422, detail="Unknown kind of event")
    if event.payload.surface_id == MCP_SURFACE_ID:
        return {"messages": await send_action(event.payload)}
    return {"messages": answer(event.payload)}
