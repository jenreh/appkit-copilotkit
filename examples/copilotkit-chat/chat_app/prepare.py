"""Gets the app ready to start: `uv run python -m chat_app.prepare`.

Writes the keys to `.env` and creates the demo user. It keeps what is already there, so it
can run before every start.
"""

import asyncio
import getpass
import logging
import os
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Final

from dotenv import dotenv_values, set_key

from appkit_auth.cli.db_key import init_db_key

ENV_FILE: Final = Path(__file__).resolve().parent.parent / ".env"
KEY_NAME: Final = "openrouter-api-key"
KEY_ALIASES: Final = (KEY_NAME, "OPENROUTER_API_KEY", "openrouter_api_key")
KEY_HELP: Final = (
    "The agents need a key from OpenRouter. It is free: "
    "https://openrouter.ai/settings/keys"
)


def ask_for_key() -> str:
    """Read the key from the terminal without showing it."""
    if not sys.stdin.isatty():
        return ""
    return getpass.getpass(f"{KEY_HELP}\nPaste your key (it stays hidden): ")


def ensure_model_key(env_file: Path, ask: Callable[[], str] = ask_for_key) -> None:
    """Ask for the key of the model, unless there is one."""
    known = dotenv_values(env_file) | os.environ
    if any(known.get(name) for name in KEY_ALIASES):
        return
    if not (key := ask().strip()):
        message = (
            f"{KEY_HELP}\nThen add this line to {env_file}:\n{KEY_NAME}=<your key>"
        )
        raise SystemExit(message)
    env_file.touch(mode=0o600)
    set_key(env_file, KEY_NAME, key, quote_mode="never")


def main() -> None:
    ensure_model_key(ENV_FILE)
    init_db_key(ENV_FILE)
    # The settings read the keys when they are imported.
    from chat_app import seed  # noqa: PLC0415

    asyncio.run(seed.main())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    main()
