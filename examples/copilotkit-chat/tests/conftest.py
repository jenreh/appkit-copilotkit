"""Runs the agents without a browser, with scripts instead of a model."""

import os
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from cryptography.fernet import Fernet

# The settings are read when the app is imported, so the keys have to exist before.
os.environ["APP_DB_ENCRYPTION_KEY"] = Fernet.generate_key().decode()
os.environ["OPENROUTER_API_KEY"] = "not-used"

import chat_app.configuration  # noqa: F401  like rxconfig.py
from appkit_commons.database.configuration import DatabaseConfig
from appkit_commons.database.session import get_async_session_manager
from appkit_commons.registry import service_registry


@pytest.fixture
async def database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> AsyncIterator[None]:
    config = service_registry().get(DatabaseConfig)
    url = f"sqlite+aiosqlite:///{tmp_path / 'chat.db'}"
    monkeypatch.setattr(config, "url_override", url)
    get_async_session_manager.cache_clear()
    yield
    await get_async_session_manager().close()
    get_async_session_manager.cache_clear()
