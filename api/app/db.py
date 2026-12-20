from collections.abc import AsyncIterator

from sqlalchemy import event
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings


class Base(DeclarativeBase):
    pass


_is_sqlite = settings.database_url.startswith("sqlite")
engine = create_async_engine(
    settings.database_url,
    echo=False,
    future=True,
    connect_args={"timeout": 30} if _is_sqlite else {},
)

if _is_sqlite:

    @event.listens_for(engine.sync_engine, "connect")
    def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:  # pragma: no cover - driver hook
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=30000")
        cursor.close()


SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db() -> None:
    from . import models  # noqa: F401  (register models on Base.metadata)

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        # Lightweight auto-migration for the tracker session isolation column.
        if _is_sqlite:
            result = await conn.exec_driver_sql("PRAGMA table_info(requests)")
            columns = {row[1] for row in result.fetchall()}
            if "session_id" not in columns:
                await conn.exec_driver_sql("ALTER TABLE requests ADD COLUMN session_id VARCHAR(64)")
            await conn.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_requests_session_id ON requests (session_id)")
        else:
            await conn.exec_driver_sql("ALTER TABLE requests ADD COLUMN IF NOT EXISTS session_id VARCHAR(64)")
            await conn.exec_driver_sql("CREATE INDEX IF NOT EXISTS ix_requests_session_id ON requests (session_id)")


async def get_session() -> AsyncIterator[AsyncSession]:
    async with SessionLocal() as session:
        yield session
