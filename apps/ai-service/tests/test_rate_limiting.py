"""Chat and per-user rate limiting."""

from app.core.auth import UserRateLimiter
from app.core.rate_limiter import WebSocketRateLimiter


def test_websocket_burst_limit_blocks_spam():
    limiter = WebSocketRateLimiter()
    results = [limiter.is_allowed("user-1")[0] for _ in range(limiter.burst_limit + 1)]

    assert all(results[: limiter.burst_limit])
    assert results[-1] is False


def test_websocket_limits_are_per_user():
    limiter = WebSocketRateLimiter()
    for _ in range(limiter.burst_limit):
        limiter.is_allowed("user-1")

    assert limiter.is_allowed("user-2")[0] is True


def test_reset_clears_a_users_limits():
    limiter = WebSocketRateLimiter()
    for _ in range(limiter.burst_limit + 1):
        limiter.is_allowed("user-1")

    limiter.reset_user_limits("user-1")

    assert limiter.is_allowed("user-1")[0] is True


def test_user_rate_limiter_enforces_the_window_limit():
    limiter = UserRateLimiter()

    assert all(limiter.is_allowed("u", limit=3) for _ in range(3))
    assert limiter.is_allowed("u", limit=3) is False
    assert limiter.is_allowed("other", limit=3) is True
