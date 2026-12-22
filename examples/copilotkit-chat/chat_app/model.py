"""The model behind the agents, from the settings in `config.yaml`."""

from pydantic_ai.models import Model

from appkit_commons.registry import service_registry
from appkit_copilotkit.configuration import build_model
from chat_app.configuration import AppConfig


def chat_model() -> Model:
    return build_model(service_registry().get(AppConfig).chat)
