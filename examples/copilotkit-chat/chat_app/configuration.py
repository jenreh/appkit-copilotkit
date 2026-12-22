"""Loads `configuration/config.yaml`. `rxconfig.py` imports it before the app."""

from pathlib import Path

from dotenv import load_dotenv

from appkit_commons.configuration.configuration import ApplicationConfig
from appkit_commons.registry import service_registry
from appkit_copilotkit.configuration import CopilotKitAgentConfig, CopilotKitConfig
from appkit_user.configuration import AuthenticationConfiguration


class AppConfig(ApplicationConfig):
    authentication: AuthenticationConfiguration
    copilotkit: CopilotKitConfig
    chat: CopilotKitAgentConfig
    """The model of all agents."""


# appkit-commons looks for `.env` above its own folder, which misses this one if the
# environment is not part of the example.
load_dotenv(Path(__file__).resolve().parent.parent / ".env")
service_registry().configure(AppConfig)
