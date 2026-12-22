"""Creates the tables that keep the chats."""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from appkit_commons.database.entities import Base
from appkit_commons.database.session import get_asyncdb_session
from appkit_copilotkit.backend.database import (
    ConversationEntryEntity,
    ConversationRecordEntity,
)

_TABLES = [ConversationEntryEntity.__table__, ConversationRecordEntity.__table__]


async def create_chat_tables() -> None:
    """Create the tables if they are missing.

    This is enough for an example. Use Alembic in an app whose tables change.
    """
    async with get_asyncdb_session() as session:
        connection = await session.connection()
        await connection.run_sync(Base.metadata.create_all, tables=_TABLES)


@asynccontextmanager
async def chat_tables_lifespan() -> AsyncGenerator[None]:
    await create_chat_tables()
    yield
