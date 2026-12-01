from functools import wraps
import logging
import os
import time
from typing import Any, Callable, TypeVar

from dotenv import load_dotenv
import requests

load_dotenv()

API_BASE: str = os.environ.get("API_BASE", "https://jsonplaceholder.typicode.com").rstrip("/")
DEFAULT_TIMEOUT: float = 5.0

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

# Silence noisy third-party urllib3 DEBUG logs so only our app's DEBUG logs show cleanly
logging.getLogger("urllib3").setLevel(logging.WARNING)

# Module-level Session shared across all service functions (pooled connections + shared headers)
session: requests.Session = requests.Session()
session.headers.update({"Accept": "application/json"})

F = TypeVar("F", bound=Callable[..., Any])


def timed(func: F) -> F:
    """Stretch: decorator that logs a function call's execution duration at DEBUG."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = (time.perf_counter() - start) * 1000
        log.debug("%s completed in %.1f ms", func.__name__, elapsed_ms)
        return result

    return wrapper  # type: ignore[return-value]


def run_five_verbs_demo() -> None:
    """Task 1.1–1.2: Execute GET, filtered GET, POST, PUT, and DELETE safely."""
    try:
        # 1. GET /users
        resp = requests.get(f"{API_BASE}/users", timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        users = resp.json()
        log.info("fetched %d users", len(users))

        # 2. GET /users?id=3 via params=
        resp = requests.get(f"{API_BASE}/users", params={"id": 3}, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        filtered = resp.json()
        log.info("user id=3 name: %s", filtered[0]["name"])

        # 3. POST /posts with json=
        new_post = {"title": "Day 13 Complete", "body": "Testing requests POST", "userId": 1}
        resp = requests.post(f"{API_BASE}/posts", json=new_post, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        created = resp.json()
        log.info("POST /posts -> status %d, id=%s", resp.status_code, created.get("id"))

        # 4. PUT /posts/1 with updated title
        updated_post = {"id": 1, "title": "Updated Day 13 Title", "body": "Updated body", "userId": 1}
        resp = requests.put(f"{API_BASE}/posts/1", json=updated_post, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        log.info("PUT /posts/1 -> status %d, title=%r", resp.status_code, resp.json().get("title"))

        # 5. DELETE /posts/1
        resp = requests.delete(f"{API_BASE}/posts/1", timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        log.info("DELETE /posts/1 -> status %d", resp.status_code)

    except requests.exceptions.Timeout:
        log.error("API timed out during five-verbs demo")
    except requests.exceptions.ConnectionError:
        log.error("API unreachable during five-verbs demo")
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("bad response: %s", status)
    except requests.exceptions.RequestException:
        log.exception("unexpected HTTP failure during five-verbs demo")


def run_failure_drill() -> None:
    """Task 1.3: Deliberately trigger 404, Timeout, and ConnectionError and catch each specifically."""
    drills: list[tuple[str, str, float]] = [
        ("404 Not Found", f"{API_BASE}/users/9999", DEFAULT_TIMEOUT),
        ("Timeout", f"{API_BASE}/users", 0.001),
        ("ConnectionError", "https://no-such-host.invalid", DEFAULT_TIMEOUT),
    ]

    for label, url, timeout_val in drills:
        try:
            resp = requests.get(url, timeout=timeout_val)
            resp.raise_for_status()
            log.info("Drill [%s] unexpectedly succeeded: %d", label, resp.status_code)
        except requests.exceptions.Timeout:
            log.error("API timed out (%s)", label)
        except requests.exceptions.ConnectionError:
            log.error("API unreachable (%s)", label)
        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            log.error("bad response: %s (%s)", status, label)
        except requests.exceptions.RequestException:
            log.exception("unexpected HTTP failure (%s)", label)


# Task 2: Tiny services layer using module-level Session
# Sprint 4 service mapping:
#   get_all_users() -> get_all
#   get_user()      -> get_one
#   create_post()   -> create


@timed
def get_all_users() -> list[dict[str, Any]]:
    """Fetch all users using the shared Session (maps to Sprint 4 `get_all`)."""
    try:
        resp = session.get(f"{API_BASE}/users", timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        log.error("get_all_users timed out")
    except requests.exceptions.ConnectionError:
        log.error("get_all_users failed: API unreachable")
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("get_all_users bad response: %s", status)
    except requests.exceptions.RequestException:
        log.exception("get_all_users unexpected HTTP error")
    return []


@timed
def get_user(user_id: int) -> dict[str, Any] | None:
    """Fetch a single user by ID (maps to Sprint 4 `get_one`). Returns None on failure."""
    try:
        resp = session.get(f"{API_BASE}/users/{user_id}", timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        log.error("get_user(%d) timed out", user_id)
    except requests.exceptions.ConnectionError:
        log.error("get_user(%d) failed: API unreachable", user_id)
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("get_user(%d) bad response: %s", user_id, status)
    except requests.exceptions.RequestException:
        log.exception("get_user(%d) unexpected HTTP error", user_id)
    return None


@timed
def create_post(title: str, body: str, user_id: int) -> dict[str, Any]:
    """Create a post via POST (maps to Sprint 4 `create`). Returns empty dict on failure."""
    payload = {"title": title, "body": body, "userId": user_id}
    try:
        resp = session.post(f"{API_BASE}/posts", json=payload, timeout=DEFAULT_TIMEOUT)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.Timeout:
        log.error("create_post timed out")
    except requests.exceptions.ConnectionError:
        log.error("create_post failed: API unreachable")
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("create_post bad response: %s", status)
    except requests.exceptions.RequestException:
        log.exception("create_post unexpected HTTP error")
    return {}


if __name__ == "__main__":
    run_five_verbs_demo()
    run_failure_drill()

    # Drive all three service functions (Sprint 4: get_all, get_one, create)
    all_users = get_all_users()
    log.info("Service get_all_users -> %d users", len(all_users))

    user_one = get_user(1)
    log.info("Service get_user(1) -> %s", user_one["name"] if user_one else None)

    missing_user = get_user(9999)
    log.info("Service get_user(9999) -> %s", missing_user)

    new_item = create_post("Sprint 4 Preview", "Session-based service call", 1)
    log.info("Service create_post -> id=%s", new_item.get("id"))


# Reflection — Why is a missing timeout= on a requests call a production incident waiting to happen?
# By default, requests waits indefinitely (timeout=None) for a server to respond.
# If a remote server crashes, drops packets, or hangs without closing the TCP connection,
# the thread making that call blocks forever. In a web server (like Flask in Sprint 4),
# each incoming user request ties up another worker thread until all workers are stuck waiting
# on the dead server—completely freezing the entire application for every user until restarted.
