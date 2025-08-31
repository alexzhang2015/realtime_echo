"""Cache service implementation"""

import json
import asyncio
from typing import Any, List, Optional
from app.core.redis import get_redis


class CacheService:
    """Redis-based cache service"""
    
    def __init__(self):
        self.redis = None
    
    async def _get_redis(self):
        """Get Redis client"""
        if not self.redis:
            self.redis = await get_redis()
        return self.redis
    
    async def get(self, key: str) -> Optional[str]:
        """Get value from cache"""
        try:
            redis_client = await self._get_redis()
            if redis_client:
                return await redis_client.get(key)
        except Exception:
            pass
        return None
    
    async def set(self, key: str, value: str, ttl: int = 3600) -> bool:
        """Set value in cache with TTL"""
        try:
            redis_client = await self._get_redis()
            if redis_client:
                await redis_client.setex(key, ttl, value)
                return True
        except Exception:
            pass
        return False
    
    async def delete(self, key: str) -> bool:
        """Delete key from cache"""
        try:
            redis_client = await self._get_redis()
            if redis_client:
                await redis_client.delete(key)
                return True
        except Exception:
            pass
        return False
    
    async def get_list(self, key: str, limit: int = 50) -> List[Any]:
        """Get list from cache"""
        try:
            redis_client = await self._get_redis()
            if redis_client:
                data = await redis_client.lrange(key, 0, limit - 1)
                return [json.loads(item) for item in data]
        except Exception:
            pass
        return []
    
    async def add_to_list(self, key: str, value: Any, max_size: int = 100) -> bool:
        """Add item to list in cache"""
        try:
            redis_client = await self._get_redis()
            if redis_client:
                await redis_client.lpush(key, json.dumps(value))
                await redis_client.ltrim(key, 0, max_size - 1)
                return True
        except Exception:
            pass
        return False