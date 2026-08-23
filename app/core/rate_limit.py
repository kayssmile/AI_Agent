"""Placeholder for request rate limiting.

The class exists so routes can later depend on rate limiting without changing
their public shape. The current implementation allows every request.
"""


class RateLimiter:
    """No-op rate limiter used until a real implementation is added."""

    async def check(self, key: str) -> None:
        """Allow the request for now."""
        return None
