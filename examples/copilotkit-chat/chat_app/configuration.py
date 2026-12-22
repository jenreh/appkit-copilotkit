"""Loads `configuration/config.yaml`. `rxconfig.py` imports it before the app."""

from appkit_commons.configuration.configuration import ApplicationConfig
from appkit_commons.registry import service_registry
from appkit_copilotkit.configuration import CopilotKitAgentConfig, CopilotKitConfig
from appkit_user.configuration import AuthenticationConfiguration


class AppConfig(ApplicationConfig):
    authentication: AuthenticationConfiguration
    copilotkit: CopilotKitConfig
    chat: CopilotKitAgentConfig
    """The model of all agents."""


service_registry().configure(AppConfig)
