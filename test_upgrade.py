import pytest
from upgrade import retry_with_backoff, compute_backoff


def test_compute_backoff_grows():
    assert compute_backoff(0) == 0.1
    assert compute_backoff(1) == 0.2
    assert compute_backoff(10) == 2.0


def test_retry_succeeds_first_try():
    calls = {"n": 0}

    def ok():
        calls["n"] += 1
        return "done"

    assert retry_with_backoff(ok, max_attempts=3) == "done"
    assert calls["n"] == 1


def test_retry_recovers_after_failures():
    calls = {"n": 0}

    def flaky():
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("boom")
        return "ok"

    assert retry_with_backoff(flaky, max_attempts=3, base_delay=0.0, jitter=False) == "ok"
    assert calls["n"] == 3


def test_retry_raises_after_exhausted():
    def always_fail():
        raise RuntimeError("nope")

    with pytest.raises(RuntimeError):
        retry_with_backoff(always_fail, max_attempts=2, base_delay=0.0, jitter=False)


def test_invalid_attempts():
    with pytest.raises(ValueError):
        retry_with_backoff(lambda: 1, max_attempts=0)
