import logging
from unittest.mock import Mock, patch

import pytest
import requests

from day15.sprint1_cli.services import fetch_trainee

PATCH_TARGET = "day15.sprint1_cli.services.requests.get"


def test_fetch_trainee_success_with_explicit_score() -> None:
    fake_resp = Mock()
    fake_resp.raise_for_status.return_value = None
    fake_resp.json.return_value = {"id": 1, "name": "Leanne Graham", "score": 88}

    with patch(PATCH_TARGET, return_value=fake_resp) as mock_get:
        record = fetch_trainee(1)

    assert record is not None
    assert record.name == "Leanne Graham"
    assert record.score == 88
    assert record.tags == ["remote"]
    mock_get.assert_called_once()


def test_fetch_trainee_derives_score_when_missing() -> None:
    fake_resp = Mock()
    fake_resp.raise_for_status.return_value = None
    fake_resp.json.return_value = {"id": 2, "name": "Ervin Howell"}

    with patch(PATCH_TARGET, return_value=fake_resp):
        record = fetch_trainee(2)

    assert record is not None
    assert record.name == "Ervin Howell"
    assert 60 <= record.score <= 100


@pytest.mark.parametrize(
    "exc",
    [
        requests.exceptions.Timeout("Request timed out"),
        requests.exceptions.ConnectionError("Offline"),
        requests.exceptions.HTTPError("500 Server Error"),
        ValueError("Invalid JSON"),
    ],
)
def test_fetch_trainee_failures_return_none(
    exc: Exception, caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.ERROR):
        with patch(PATCH_TARGET, side_effect=exc) as mock_get:
            result = fetch_trainee(99)

    assert result is None
    mock_get.assert_called_once()
    assert len(caplog.records) >= 1


def test_fetch_trainee_invalid_payload_returns_none() -> None:
    fake_resp = Mock()
    fake_resp.raise_for_status.return_value = None
    fake_resp.json.return_value = ["unexpected-list"]

    with patch(PATCH_TARGET, return_value=fake_resp):
        assert fetch_trainee(3) is None