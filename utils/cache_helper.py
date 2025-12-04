"""
Caching utilities for performance optimization
"""
import threading
import time
from typing import Any, Optional

class Cache:
    """Thread-safe in-memory cache with TTL"""
    
    def __init__(self, default_ttl: int = 600):
        self._cache = {}
        self._timestamps = {}
        self._lock = threading.Lock()
        self.default_ttl = default_ttl
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if not expired"""
        with self._lock:
            if key not in self._cache:
                return None
            
            timestamp = self._timestamps.get(key, 0)
            if time.time() - timestamp > self.default_ttl:
                # Expired
                del self._cache[key]
                del self._timestamps[key]
                return None
            
            return self._cache[key]
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache with TTL"""
        with self._lock:
            self._cache[key] = value
            self._timestamps[key] = time.time()
            if ttl:
                # Store custom TTL for this key
                pass  # Using default TTL for simplicity
    
    def delete(self, key: str) -> None:
        """Delete key from cache"""
        with self._lock:
            self._cache.pop(key, None)
            self._timestamps.pop(key, None)
    
    def clear(self) -> None:
        """Clear all cache"""
        with self._lock:
            self._cache.clear()
            self._timestamps.clear()
    
    def invalidate_pattern(self, pattern: str) -> None:
        """Invalidate all keys matching pattern"""
        with self._lock:
            keys_to_delete = [k for k in self._cache.keys() if pattern in k]
            for key in keys_to_delete:
                del self._cache[key]
                del self._timestamps[key]

# Global cache instance
cache = Cache(default_ttl=600)

