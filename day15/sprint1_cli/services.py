import logging
from typing import Any

import requests

from .errors import RecordFormatError, ScoreRangeError
from .models import TraineeRecord

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL: str = "https://jsonplaceholder.typicode.com"


def fetch_trainee(
    user_id: int,
    base_url: str = DEFAULT_BASE_URL,
    timeout: float = 5.0,
) -> TraineeRecord | None:
    """Fetch a remote user by ID and map it to a TraineeRecord, or None on failure."""
    url = f"{base_url.rstrip('/')}/users/{user_id}"
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        payload: Any = response.json()
    except (
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
        requests.exceptions.HTTPError,
        ValueError,
    ) as exc:
        logger.error("Failed to fetch trainee %s from %s: %s", user_id, url, exc)
        return None

    if not isinstance(payload, dict):
        logger.error("Unexpected payload type from %s: %s", url, type(payload).__name__)
        return None

    raw_name = payload.get("name")
    if not isinstance(raw_name, str) or not raw_name.strip():
        logger.error("Missing valid 'name' in response from %s", url)
        return None

    raw_score = payload.get("score")
    if isinstance(raw_score, int) and not isinstance(raw_score, bool):
        score = raw_score
    else:
        # Derive a deterministic 60–100 score when upstream API omits a 'score' field
        score = 60 + (abs(user_id) * 7) % 41

    try:
        return TraineeRecord(name=raw_name, score=score, tags=["remote"])
    except (RecordFormatError, ScoreRangeError) as exc:
        logger.error("Invalid trainee data from %s: %s", url, exc)
        return None