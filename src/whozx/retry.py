"""Retry helpers for timeout-bound upstream operations."""

from __future__ import annotations

import time
from collections.abc import Callable


def run_with_retry[T](
    operation: Callable[[], T],
    retry_count: int,
    retry_delay_seconds: float,
    retry_on: tuple[type[BaseException], ...],
) -> T:
    """Run operation with linear backoff when matching retryable exceptions."""

    attempts = retry_count + 1
    last_error: BaseException | None = None

    for attempt in range(attempts):
        try:
            return operation()
        except retry_on as exc:
            last_error = exc
            if attempt >= retry_count:
                break
            time.sleep(retry_delay_seconds * (attempt + 1))

    if last_error is not None:
        raise last_error

    raise RuntimeError("Retry loop ended without operation result or error")
