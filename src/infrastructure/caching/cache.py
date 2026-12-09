"""Simple in-memory cache for static and semi-static data."""
from __future__ import annotations

import time
import logging
from dataclasses import dataclass
from typing import Generic, TypeVar, Callable

T = TypeVar('T')
logger = logging.getLogger(__name__)


@dataclass
class Cache(Generic[T]):
    """Thread-safe in-memory cache with TTL (time-to-live).

    Use this to avoid recomputing static or semi-static data (like template lists)
    on every call. The cache automatically refreshes after TTL expires.

    Example:
        >>> def load_templates():
        ...     return list_templates_handler.handle(settings)
        >>> cache = Cache(compute=load_templates, ttl_seconds=3600)
        >>> templates = cache.get()  # First call computes
        >>> templates = cache.get()  # Subsequent calls within 1h return cached
    """
    compute: Callable[[], T]
    ttl_seconds: int = 3600

    def __post_init__(self) -> None:
        """Initialize cache state."""
        self._cached: T | None = None
        self._timestamp: float = 0

    def get(self) -> T:
        """Get cached value or compute fresh if expired.

        Thread-safe (best-effort; multiple threads may compute simultaneously on expiry).
        """
        now = time.time()
        if self._cached is None or (now - self._timestamp) > self.ttl_seconds:
            logger.debug(f"Cache miss or expired, recomputing (TTL={self.ttl_seconds}s)")
            self._cached = self.compute()
            self._timestamp = now
        return self._cached

    def invalidate(self) -> None:
        """Force cache refresh on next access."""
        logger.debug("Cache invalidated manually")
        self._cached = None
        self._timestamp = 0
