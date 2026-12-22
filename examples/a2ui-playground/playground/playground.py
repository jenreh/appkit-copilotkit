"""The app. Reflex imports this module, because it has the name of the app."""

import reflex as rx

import appkit_mantine as mn
from appkit_a2ui.components import a2ui_surface
from playground.api import ACTION_PATH, api
from playground.mcp_server import SURFACE_ID as MCP_SURFACE_ID
from playground.specs import SPECS
from playground.states import SURFACE_ID, ExpressState, McpState


def _surface(messages: rx.Var[str], surface_id: str) -> rx.Component:
    api_url = rx.config.get_config().api_url.rstrip("/")
    return a2ui_surface(messages, surface_id, action_url=f"{api_url}{ACTION_PATH}")


def _layout(*content: rx.Component) -> rx.Component:
    return mn.app_shell(
        mn.app_shell.header(
            mn.group(
                mn.title("A2UI playground", order=3),
                rx.link("Express", href="/"),
                rx.link("MCP tool", href="/mcp"),
                h="100%",
                px="md",
            ),
        ),
        mn.app_shell.main(mn.container(*content, size="xl")),
        header={"height": 60},
        padding="md",
    )


def _editor() -> rx.Component:
    return mn.stack(
        mn.group(
            *(
                mn.button(name, variant="light", on_click=ExpressState.choose(name))
                for name in SPECS
            ),
            mn.button(
                "Draw",
                loading=ExpressState.drawing,
                on_click=ExpressState.draw,
                ml="auto",
            ),
        ),
        mn.textarea(
            label="A2UI Express",
            value=ExpressState.spec,
            on_change=ExpressState.set_spec,
            rows=24,
            styles={"input": {"fontFamily": "monospace", "fontSize": "12px"}},
        ),
        rx.cond(
            ExpressState.error != "",
            mn.alert(ExpressState.error, title="The spec is wrong", color="red"),
        ),
    )


@rx.page(route="/", title="A2UI Express", on_load=ExpressState.draw)
def express_page() -> rx.Component:
    return _layout(
        mn.text(
            "A model writes a surface as text. The surface is drawn while the text "
            "arrives. Change the text and press Draw.",
            c="dimmed",
            mb="md",
        ),
        mn.simple_grid(
            _editor(),
            _surface(ExpressState.messages, SURFACE_ID),
            cols={"base": 1, "md": 2},
        ),
    )


@rx.page(route="/mcp", title="A2UI from an MCP tool", on_load=McpState.load)
def mcp_page() -> rx.Component:
    return _layout(
        mn.text(
            "The tool service_status of an MCP server sent this surface. The button "
            "calls the server again, which answers with new data.",
            c="dimmed",
            mb="md",
        ),
        _surface(McpState.messages, MCP_SURFACE_ID),
    )


app = rx.App(api_transformer=api)
