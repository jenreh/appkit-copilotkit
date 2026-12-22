"""The setup that runs before the app starts for the first time."""

from pathlib import Path

import pytest
from dotenv import dotenv_values

from chat_app import prepare


@pytest.fixture(autouse=True)
def no_key_in_the_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("openrouter-api-key", "OPENROUTER_API_KEY", "openrouter_api_key"):
        monkeypatch.delenv(name, raising=False)


def _never_ask() -> str:
    pytest.fail("There is a key already")


def test_the_typed_key_is_written_to_the_file(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"

    prepare.ensure_model_key(env_file, ask=lambda: " typed ")

    assert dotenv_values(env_file) == {"openrouter-api-key": "typed"}
    assert env_file.stat().st_mode & 0o077 == 0


def test_a_key_in_the_file_is_kept(tmp_path: Path) -> None:
    env_file = tmp_path / ".env"
    env_file.write_text("openrouter-api-key=mine\n")

    prepare.ensure_model_key(env_file, ask=_never_ask)

    assert env_file.read_text() == "openrouter-api-key=mine\n"


def test_a_key_in_the_environment_is_enough(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OPENROUTER_API_KEY", "mine")

    prepare.ensure_model_key(tmp_path / ".env", ask=_never_ask)

    assert not (tmp_path / ".env").exists()


def test_without_a_key_it_says_where_to_get_one(tmp_path: Path) -> None:
    with pytest.raises(SystemExit, match=r"openrouter\.ai/settings/keys"):
        prepare.ensure_model_key(tmp_path / ".env", ask=lambda: "")

    assert not (tmp_path / ".env").exists()
