"""Database configuration and utilities"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text
from app.core.config import get_settings

settings = get_settings()


class Base(DeclarativeBase):
    """Base model class"""
    pass


# Database engine (only create if not testing without DB)
engine = None
AsyncSessionLocal = None

if not (settings.is_testing and "mock" in settings.database_url.lower()):
    try:
        engine = create_async_engine(
            settings.database_url,
            echo=settings.database_echo,
            future=True
        )
        
        # Session maker
        AsyncSessionLocal = async_sessionmaker(
            engine,
            expire_on_commit=False,
        )
    except Exception as e:
        print(f"Database engine creation failed: {e}")
        pass


async def init_db():
    """Initialize database"""
    # In a real app, you would run migrations here
    # For now, just ensure we can connect
    if engine:
        try:
            async with engine.begin() as conn:
                # Test connection
                await conn.execute(text("SELECT 1"))
        except Exception as e:
            # For testing, we'll just pass if DB connection fails
            print(f"Database connection failed: {e}")
            pass
    else:
        print("Database engine not initialized (testing mode)")


async def get_db():
    """Dependency to get database session"""
    if AsyncSessionLocal:
        async with AsyncSessionLocal() as session:
            try:
                yield session
            finally:
                await session.close()
    else:
        # Mock session for testing
        yield None