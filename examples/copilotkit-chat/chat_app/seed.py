"""Creates the demo user: `uv run python -m chat_app.seed`.

Only for this example. The first administrator of your own app comes from
`appkit-auth bootstrap-admin`.
"""

import asyncio
import logging
from typing import Final

import chat_app.configuration  # noqa: F401  loads the settings
from appkit_auth.database import init_user_database
from appkit_auth.users import UserCreate, UserUpdate
from appkit_auth.wiring import get_user_service
from appkit_commons.database.session import get_async_session_manager

logger = logging.getLogger(__name__)

DEMO_EMAIL: Final = "erin@example.com"
# It is in the documentation, so the user is only for your own computer. Never run this
# module in an app that other people can reach.
DEMO_PASSWORD: Final = "Demo-Password-1"  # noqa: S105  betterleaks:allow


async def seed(password: str) -> None:
    """Create the tables and the user. A user who exists gets this password."""
    await init_user_database()
    users = get_user_service()
    if user := await users.find_by_email(DEMO_EMAIL):
        await users.update(user.user_id, UserUpdate(password=password))
        return
    await users.create(
        UserCreate(email=DEMO_EMAIL, name="Erin", is_verified=True, password=password)
    )


async def main() -> None:
    try:
        await seed(DEMO_PASSWORD)
    finally:
        await get_async_session_manager().close()
    logger.info("Sign in as %s with the password from README.md", DEMO_EMAIL)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    asyncio.run(main())
