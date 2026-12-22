"""The layouts of the pages."""

from collections.abc import Callable
from typing import Any

import reflex as rx

import appkit_mantine as mn
from appkit_user.authentication.components import logout_button


def app_layout(content: rx.Component) -> rx.Component:
    """For pages that need a login."""
    return mn.app_shell(
        mn.app_shell.header(
            mn.group(
                mn.title("Copilot chats", order=3, visible_from="sm"),
                rx.link("Todos", href="/"),
                rx.link("Cards", href="/cards"),
                rx.link("Surfaces", href="/surfaces"),
                rx.box(
                    logout_button("Sign out", variant="default"), margin_left="auto"
                ),
                h="100%",
                px="md",
                wrap="nowrap",
            ),
        ),
        mn.app_shell.main(content),
        header={"height": 60},
        padding="md",
    )


def public_layout(
    route: str | None = None, title: str | None = None, on_load: Any = None
) -> Callable[[Callable[[], rx.Component]], rx.Component]:
    """For the login page of appkit-user."""

    def decorator(content: Callable[[], rx.Component]) -> rx.Component:
        @rx.page(route=route, title=title, on_load=on_load)
        def page() -> rx.Component:
            return rx.box(content(), padding_top="12vh")

        return page

    return decorator
