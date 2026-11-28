import time
from typing import Dict, Any, Optional, Callable


class MemoryCache:
    """Ultra-lightweight in-memory TTL cache to eliminate redundant DB aggregations."""

    def __init__(self):
        self._store: Dict[str, Dict[str, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        if key in self._store:
            entry = self._store[key]
            if time.time() < entry["expires_at"]:
                return entry["data"]
            else:
                del self._store[key]
        return None

    def set(self, key: str, value: Any, ttl_seconds: float = 3.0) -> None:
        self._store[key] = {
            "data": value,
            "expires_at": time.time() + ttl_seconds
        }

    def clear(self) -> None:
        self._store.clear()


cache = MemoryCache()
