from collections.abc import Callable
from functools import wraps
import logging
from typing import Any, TypeVar
from unittest.mock import Mock, patch

import pytest
import requests

import day13.assignment4_requests as services


# ==========================================
# TASK 1: The network, faked (via requests.Session)
# ==========================================


def test_get_user_success() -> None:
    # Arrange
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 3, "name": "Alice", "email": "alice@example.com"}

    # Act
    with patch.object(requests.Session, "get", return_value=fake_response) as mock_get:
        user = services.get_user(3)

    # Assert
    assert user is not None
    assert user["name"] == "Alice"
    mock_get.assert_called_once()


@pytest.mark.parametrize(
    "network_error",
    [
        requests.exceptions.Timeout("Connection timed out"),
        requests.exceptions.ConnectionError("DNS resolution failed"),
    ],
)
def test_get_user_network_failures_return_none(
    network_error: requests.exceptions.RequestException,
    caplog: pytest.LogCaptureFixture,
) -> None:
    # Arrange & Act
    with caplog.at_level(logging.ERROR):
        with patch.object(requests.Session, "get", side_effect=network_error) as mock_get:
            result = services.get_user(3)

    # Assert — no exception escapes, returns None, and logs the failure
    assert result is None
    mock_get.assert_called_once()
    assert len(caplog.records) >= 1


def test_create_post_verifies_call() -> None:
    # Arrange
    payload = {"title": "Sprint 1", "body": "Mocking requests", "userId": 1}
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 101, **payload}

    # Act
    with patch.object(requests.Session, "post", return_value=fake_response) as mock_post:
        created = services.create_post("Sprint 1", "Mocking requests", 1)

    # Assert — verify the call URL and json= payload
    assert created is not None
    mock_post.assert_called_once()
    call_args, call_kwargs = mock_post.call_args
    assert len(call_args) >= 1 and "/post" in call_args[0]
    assert call_kwargs.get("json") == payload


# ==========================================
# TASK 2: Coverage closes the day
# ==========================================


def test_get_user_http_error_returns_none() -> None:
    """Closes the Missing HTTPError branch from raise_for_status()."""
    # Arrange
    fake_response = Mock()
    fake_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")

    # Act
    with patch.object(requests.Session, "get", return_value=fake_response) as mock_get:
        result = services.get_user(999)

    # Assert
    assert result is None
    mock_get.assert_called_once()


# Coverage run on day13.assignment4_requests (after adding test_get_user_http_error_returns_none):
# Name                            Stmts   Miss  Cover   Missing
# -------------------------------------------------------------
# day13\assignment4_requests.py     132     81    39%   47-86, 91-110, 123-136, 153-154, 166-175, 179-193
# -------------------------------------------------------------
# TOTAL                             132     81    39%

# Final percentage: 39% coverage across the full Day 13 file (covering get_user and
# create_post paths, while lines 47-136 and 179-193 are separate Day 13 functions like
# put/delete/CLI main); if I had ten more minutes, I would test lines 153-154 (JSONDecodeError).

# ==========================================
# STRETCH: Fail-then-succeed with @retry
# ==========================================

T = TypeVar("T")


def retry(max_attempts: int = 3) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Day 9 retry decorator factory that retries when a call returns None."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> T:
            result: Any = None
            for _ in range(max_attempts):
                result = func(*args, **kwargs)
                if result is not None:
                    return result
            return result

        return wrapper

    return decorator


def test_retry_get_user_fail_then_succeed() -> None:
    # Arrange
    fake_response = Mock()
    fake_response.raise_for_status.return_value = None
    fake_response.json.return_value = {"id": 3, "name": "Alice"}

    retrying_get_user = retry(max_attempts=3)(services.get_user)

    # Act — 1st call raises Timeout (returns None), 2nd call succeeds
    with patch.object(
        requests.Session,
        "get",
        side_effect=[requests.exceptions.Timeout("Transient timeout"), fake_response],
    ) as mock_get:
        user = retrying_get_user(3)

    # Assert
    assert user == {"id": 3, "name": "Alice"}
    assert mock_get.call_count == 2


# ==========================================
# REFLECTION
# ==========================================
# 1. Network/server unavailability: Real-network tests fail whenever Wi-Fi drops,
#    corporate firewalls block outbound traffic, or the external API experiences an
#    outage during a live review demo—even when our application code is completely valid.
# 2. Non-deterministic responses and latency: Live endpoints can rate-limit requests,
#    change database records over time, or introduce multi-second latency, turning fast
#    deterministic unit tests into slow, flaky tests.