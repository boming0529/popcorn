"""Database connection and session management."""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import declarative_base

from src.shared.config import get_settings
from src.shared.utils import get_logger

logger = get_logger(__name__)

# SQLAlchemy Base for ORM models
Base = declarative_base()

# Global engine and session maker
_engine = None
_async_session_maker = None


def init_database() -> None:
    """Initialize database engine and session maker."""
    global _engine, _async_session_maker
    
    settings = get_settings()
    
    logger.info(f"Initializing database connection: {settings.database_url.split('@')[-1]}")
    
    _engine = create_async_engine(
        settings.database_url,
        echo=settings.log_level == "DEBUG",
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=10,
    )
    
    _async_session_maker = async_sessionmaker(
        _engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    logger.info("Database initialized successfully")


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Get database session.
    
    Yields:
        AsyncSession: Database session
        
    Raises:
        RuntimeError: If database is not initialized
    """
    if _async_session_maker is None:
        raise RuntimeError("Database not initialized. Call init_database() first.")
    
    async with _async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def close_database() -> None:
    """Close database connections."""
    global _engine
    
    if _engine:
        logger.info("Closing database connections")
        await _engine.dispose()
        logger.info("Database connections closed")
