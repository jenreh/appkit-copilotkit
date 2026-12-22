"""The app. Reflex imports this module, because it has the name of the app."""

import logging

import reflex as rx
from fastapi import FastAPI

import chat_app.pages  # noqa: F401  registers the pages
from appkit_copilotkit.backend.runtime import (
    agent_registry,
    conversation_store,
    create_copilotkit_router,
)
from appkit_copilotkit.configuration import copilotkit_config
from appkit_user.authentication import add_session_guard, install_session_filter
from chat_app.agents import cards, surfaces, todos
from chat_app.database import chat_tables_lifespan
from chat_app.model import chat_model

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


def create_api() -> FastAPI:
    """The routes that the chats in the browser call. All of them need a login."""
    registry = agent_registry()
    model = chat_model()
    for agent in (todos, cards, surfaces):
        registry.register(agent.registration(model))
    api = FastAPI(title="Copilot chats")
    api.include_router(
        create_copilotkit_router(
            registry, conversation_store=conversation_store(copilotkit_config())
        )
    )
    return api


# add_session_guard guards page loads in production, when Reflex serves the pages itself.
app = rx.App(api_transformer=[create_api(), add_session_guard])
# Guards every event, and creates or upgrades the auth_* tables at the start.
install_session_filter(app)
app.register_lifespan_task(chat_tables_lifespan)
