"""Asynchronous SQLAlchemy database setup and session management."""

import logging
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from core.config import settings

logger = logging.getLogger("core.database")

# Create the async engine.
# Using pool_pre_ping=True to check connection health before query execution (resilient to disconnects)
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20
)

# Async session maker factory
async_session_maker = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency for injecting asynchronous SQLAlchemy sessions into routes."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            logger.error(f"Transaction failed, rolling back session: {str(e)}")
            await session.rollback()
            raise
        finally:
            await session.close()
