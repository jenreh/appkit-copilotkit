"""The states of the two pages."""

import asyncio
import json
from collections.abc import AsyncGenerator, Iterator
from typing import Any, Final

import reflex as rx

from appkit_a2ui.catalogs import mantine_catalog
from appkit_a2ui.constants import A2UI_VERSION
from appkit_a2ui.streaming import SurfaceStream
from appkit_a2ui.validation import A2uiSpecError
from playground.mcp_host import call_tool
from playground.specs import DASHBOARD, SPECS

SURFACE_ID: Final = "playground"
CHUNK_CHARS: Final = 24
CHUNK_DELAY_S: Final = 0.04


def replace_surface(surface_id: str, messages: list[dict[str, Any]]) -> str:
    """Messages that draw a surface again, also if the browser has it already."""
    delete = {"version": A2UI_VERSION, "deleteSurface": {"surfaceId": surface_id}}
    return json.dumps([delete, *messages])


def stream_surface(spec: str) -> Iterator[str]:
    """The surface after each piece of the spec that changes it.

    Raises:
        A2uiSpecError: If the spec is wrong. The text says what to correct.
    """
    stream = SurfaceStream(SURFACE_ID, [mantine_catalog()])
    for start in range(0, len(spec), CHUNK_CHARS):
        changed = stream.feed(spec[start : start + CHUNK_CHARS]).changed
        if changed and (messages := stream.snapshot()):
            yield replace_surface(SURFACE_ID, messages)
    yield replace_surface(SURFACE_ID, stream.close())


class ExpressState(rx.State):
    """Draws the text of the editor as if a model was writing it."""

    spec: str = DASHBOARD
    messages: str = ""
    error: str = ""
    drawing: bool = False

    @rx.event
    def set_spec(self, spec: str) -> None:
        self.spec = spec

    @rx.event
    def choose(self, name: str) -> Any:
        self.spec = SPECS[name]
        return ExpressState.draw

    @rx.event
    async def draw(self) -> AsyncGenerator[None]:
        self.error = ""
        self.drawing = True
        try:
            for messages in stream_surface(self.spec):
                self.messages = messages
                yield
                await asyncio.sleep(CHUNK_DELAY_S)
        except A2uiSpecError as error:
            self.error = str(error)
        finally:
            self.drawing = False


class McpState(rx.State):
    """Shows the surface that belongs to a tool of the MCP server."""

    messages: str = ""

    @rx.event
    async def load(self) -> None:
        surface_id, messages = await call_tool("service_status")
        self.messages = replace_surface(surface_id, messages)
