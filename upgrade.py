"""Retry helper with exponential backoff and jitter for HTTP calls.

Upgrade added in fork t10-day04-requests (upstream psf/requests, Apache-2.0).
"""
import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


def retry_with_backoff(
    func: Callable[[], T],
    max_attempts: int = 3,
    base_delay: float = 0.1,
    max_delay: float = 2.0,
    jitter: bool = True,
    retry_on: tuple = (Exception,),
) -> T:
    """Call func, retrying on retry_on exceptions with exponential backoff.

    Returns the first successful result. Raises the last exception if all
    attempts fail.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")
    last_exc = None
    for attempt in range(max_attempts):
        try:
            return func()
        except retry_on as exc:
            last_exc = exc
            if attempt == max_attempts - 1:
                break
            delay = min(base_delay * (2 ** attempt), max_delay)
            if jitter:
                delay = random.uniform(0, delay)
            time.sleep(delay)
    assert last_exc is not None
    raise last_exc


def compute_backoff(attempt: int, base_delay: float = 0.1, max_delay: float = 2.0) -> float:
    """Pure helper: backoff delay for a given attempt index (no sleep)."""
    return min(base_delay * (2 ** attempt), max_delay)
