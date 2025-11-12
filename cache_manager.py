"""Cache manager for storing frequent queries and responses."""
import hashlib
import json
from typing import Optional, Dict, Any
from datetime import datetime, timedelta

from loguru import logger
from config import settings


class CacheManager:
    """In-memory cache manager for frequent queries."""
    
    def __init__(self):
        """Initialize cache manager."""
        self.cache: Dict[str, Dict[str, Any]] = {}
        self.ttl = settings.cache_ttl_seconds
        logger.info("CacheManager initialized (in-memory)")
    
    def _generate_cache_key(self, query: str) -> str:
        """Generate cache key from query."""
        return hashlib.md5(query.lower().strip().encode()).hexdigest()
    
    def get(self, query: str) -> Optional[Dict[str, Any]]:
        """Get cached response for query."""
        cache_key = self._generate_cache_key(query)
        
        if cache_key in self.cache:
            entry = self.cache[cache_key]
            
            # Check if entry is expired
            if datetime.utcnow() < entry['expires_at']:
                logger.info(f"Cache HIT for query: {query[:50]}...")
                return entry['data']
            else:
                # Remove expired entry
                del self.cache[cache_key]
                logger.info(f"Cache EXPIRED for query: {query[:50]}...")
        
        logger.info(f"Cache MISS for query: {query[:50]}...")
        return None
    
    def set(self, query: str, data: Dict[str, Any]):
        """Cache response for query."""
        cache_key = self._generate_cache_key(query)
        
        self.cache[cache_key] = {
            'data': data,
            'cached_at': datetime.utcnow(),
            'expires_at': datetime.utcnow() + timedelta(seconds=self.ttl)
        }
        
        logger.info(f"Cached response for query: {query[:50]}...")
    
    def clear(self):
        """Clear all cache entries."""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def cleanup_expired(self):
        """Remove expired cache entries."""
        now = datetime.utcnow()
        expired_keys = [
            key for key, entry in self.cache.items()
            if now >= entry['expires_at']
        ]
        
        for key in expired_keys:
            del self.cache[key]
        
        if expired_keys:
            logger.info(f"Cleaned up {len(expired_keys)} expired cache entries")


# Global cache manager instance
cache_manager = CacheManager()
