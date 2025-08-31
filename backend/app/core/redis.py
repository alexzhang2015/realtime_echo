"""Redis configuration and utilities"""

import redis.asyncio as redis
from app.core.config import get_settings

settings = get_settings()

# Redis client
redis_client = None


async def init_redis():
    """Initialize Redis connection"""
    global redis_client
    try:
        redis_client = redis.from_url(
            settings.redis_url,
            encoding="utf-8",
            decode_responses=True
        )
        # Test connection
        await redis_client.ping()
    except Exception as e:
        # For testing, we'll just pass if Redis connection fails
        print(f"Redis connection failed: {e}")
        pass


async def get_redis():
    """Get Redis client"""
    return redis_client