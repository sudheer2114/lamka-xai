from typing import Any, Optional
import logging
from cachetools import TTLCache

logger = logging.getLogger(__name__)

class CacheService:
    """
    Mock Redis Cache Service (Compliance: Slide 16 Dataflow Diagram).
    Currently implemented using in-memory TTLCache for MVP.
    """
    
    def __init__(self):
        # Simulating Redis with in-memory cache
        self._cache = TTLCache(maxsize=1000, ttl=3600)
        logger.info("Cache Service (Mock Redis) initialized.")

    def get(self, key: str) -> Optional[Any]:
        val = self._cache.get(key)
        if val:
            logger.info(f"Cache Hit for key: {key}")
        return val

    def set(self, key: str, value: Any, ttl: int = 3600):
        self._cache[key] = value
        logger.info(f"Cache Set for key: {key}")
