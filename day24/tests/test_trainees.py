# ============================================================================
# Status Code Coverage Table (Day 24 Assignment 4):
#
# 200 -> test_list_trainees_filter_and_pagination_200,
#        test_batches_list_and_relationship_200,
#        test_full_trainee_lifecycle
# 201 -> test_full_trainee_lifecycle, test_batches_list_and_relationship_200
# 204 -> test_full_trainee_lifecycle
# 400 -> test_create_trainee_missing_field_400,
#        test_create_trainee_invalid_json_400,
#        test_create_trainee_bad_types_and_pagination_400,
#        test_batch_validation_and_missing_400_404
# 404 -> test_get_missing_trainee_404,
#        test_unknown_route_returns_json_404,
#        test_delete_missing_trainee_404,
#        test_update_missing_or_bad_batch_404,
#        test_batch_validation_and_missing_400_404
# 405 -> test_method_not_allowed_returns_json_405
# 409 -> test_duplicate_email_returns_409
# 422 -> test_create_trainee_bad_score_422
# 500 -> test_unhandled_exception_returns_json_500,
#        test_unhandled_trainee_error_subclass_500
# ============================================================================

from api.exceptions import TraineeError


def test_full_trainee_lifecycle(client, sample_batch):
    # CREATE (201)
    create = client.post(
        "/api/v1/trainees",
        json={
            "name": "Frank",
            "email": "frank@example.com",
            "score": 70,
            "batch_id": sample_batch,
        },
    )
    assert create.status_code == 201
    created_data = create.get_json()["data"]
    assert created_data["name"] == "Frank"
    assert created_data["score"] == 70
    trainee_id = created_data["id"]

    # READ (200)
    get_resp = client.get(f"/api/v1/trainees/{trainee_id}")
    assert get_resp.status_code == 200
    assert get_resp.get_json()["data"]["email"] == "frank@example.com"

    # PATCH (200)
    patch = client.patch(f"/api/v1/trainees/{trainee_id}", json={"score": 85})
    assert patch.status_code == 200
    assert patch.get_json()["data"]["score"] == 85

    # PUT full replace (200)
    put = client.put(
        f"/api/v1/trainees/{trainee_id}",
        json={
            "name": "Frank Updated",
            "email": "frank.updated@example.com",
            "score": 91,
            "batch_id": sample_batch,
        },
    )
    assert put.status_code == 200
    assert put.get_json()["data"]["name"] == "Frank Updated"

    # DELETE (204)
    delete = client.delete(f"/api/v1/trainees/{trainee_id}")
    assert delete.status_code == 204
    assert delete.data == b""

    # CONFIRM GONE (404)
    confirm = client.get(f"/api/v1/trainees/{trainee_id}")
    assert confirm.status_code == 404
    assert confirm.get_json()["status"] == "error"


def test_list_trainees_filter_and_pagination_200(client, sample_batch):
    empty = client.get("/api/v1/trainees")
    assert empty.status_code == 200
    assert empty.get_json()["data"] == []

    for name, email, score in [
        ("Alice", "alice@example.com", 90),
        ("Bob", "bob@example.com", 45),
        ("Cara", "cara@example.com", 75),
    ]:
        client.post(
            "/api/v1/trainees",
            json={"name": name, "email": email, "score": score, "batch_id": sample_batch},
        )

    passing = client.get("/api/v1/trainees?status=passing&page=1&per_page=1")
    assert passing.status_code == 200
    body = passing.get_json()
    assert len(body["data"]) == 1
    assert body["data"][0]["name"] == "Alice"
    assert body["page"] == 1
    assert body["per_page"] == 1


def test_create_trainee_missing_field_400(client, sample_batch):
    resp = client.post(
        "/api/v1/trainees",
        json={"name": "Bob", "batch_id": sample_batch},
    )
    assert resp.status_code == 400
    assert resp.get_json()["status"] == "error"


def test_create_trainee_invalid_json_400(client):
    resp = client.post("/api/v1/trainees", data="not json", content_type="application/json")
    assert resp.status_code == 400
    assert resp.get_json()["status"] == "error"


def test_create_trainee_bad_types_and_pagination_400(client, sample_batch):
    bad_name = client.post(
        "/api/v1/trainees",
        json={"name": " ", "email": "a@example.com", "score": 50, "batch_id": sample_batch},
    )
    assert bad_name.status_code == 400

    bad_email = client.post(
        "/api/v1/trainees",
        json={"name": "Amy", "email": "invalid", "score": 50, "batch_id": sample_batch},
    )
    assert bad_email.status_code == 400

    bad_score_type = client.post(
        "/api/v1/trainees",
        json={"name": "Amy", "email": "amy@example.com", "score": True, "batch_id": sample_batch},
    )
    assert bad_score_type.status_code == 400

    bad_batch_type = client.post(
        "/api/v1/trainees",
        json={"name": "Amy", "email": "amy@example.com", "score": 50, "batch_id": "one"},
    )
    assert bad_batch_type.status_code == 400

    bad_page = client.get("/api/v1/trainees?page=0&per_page=10")
    assert bad_page.status_code == 400

    # Empty PATCH payload
    created = client.post(
        "/api/v1/trainees",
        json={"name": "Amy", "email": "amy@example.com", "score": 50, "batch_id": sample_batch},
    ).get_json()["data"]["id"]
    empty_patch = client.patch(f"/api/v1/trainees/{created}", json={})
    assert empty_patch.status_code == 400


def test_create_trainee_bad_score_422(client, sample_batch):
    resp = client.post(
        "/api/v1/trainees",
        json={
            "name": "Eve",
            "email": "eve@example.com",
            "score": 150,
            "batch_id": sample_batch,
        },
    )
    assert resp.status_code == 422
    assert "0-100" in resp.get_json()["message"]


def test_duplicate_email_returns_409(client, sample_batch):
    payload = {
        "name": "Raj",
        "email": "dup@example.com",
        "score": 80,
        "batch_id": sample_batch,
    }
    first = client.post("/api/v1/trainees", json=payload)
    assert first.status_code == 201

    second = client.post("/api/v1/trainees", json=payload)
    assert second.status_code == 409
    assert second.get_json()["status"] == "error"


def test_get_missing_trainee_404(client):
    resp = client.get("/api/v1/trainees/99999")
    assert resp.status_code == 404
    assert resp.get_json()["status"] == "error"


def test_delete_missing_trainee_404(client):
    resp = client.delete("/api/v1/trainees/99999")
    assert resp.status_code == 404
    assert resp.get_json()["status"] == "error"


def test_update_missing_or_bad_batch_404(client, sample_batch):
    missing_trainee = client.patch("/api/v1/trainees/99999", json={"score": 50})
    assert missing_trainee.status_code == 404

    missing_batch_post = client.post(
        "/api/v1/trainees",
        json={"name": "Jay", "email": "jay@example.com", "score": 60, "batch_id": 99999},
    )
    assert missing_batch_post.status_code == 404

    tid = client.post(
        "/api/v1/trainees",
        json={"name": "Jay", "email": "jay@example.com", "score": 60, "batch_id": sample_batch},
    ).get_json()["data"]["id"]
    missing_batch_patch = client.patch(f"/api/v1/trainees/{tid}", json={"batch_id": 99999})
    assert missing_batch_patch.status_code == 404


def test_unknown_route_returns_json_404(client):
    resp = client.get("/api/v1/nonexistent-route")
    assert resp.status_code == 404
    assert resp.is_json
    assert resp.get_json()["status"] == "error"


def test_method_not_allowed_returns_json_405(client):
    resp = client.delete("/api/v1/trainees")
    assert resp.status_code == 405
    assert resp.is_json
    assert resp.get_json()["status"] == "error"


def test_batches_list_and_relationship_200(client):
    create = client.post(
        "/api/v1/batches",
        json={"name": "Batch-Dec-2026", "started_on": "2026-12-01"},
    )
    assert create.status_code == 201
    batch_id = create.get_json()["data"]["id"]

    client.post(
        "/api/v1/trainees",
        json={
            "name": "Maya",
            "email": "maya@example.com",
            "score": 88,
            "batch_id": batch_id,
        },
    )

    batches_resp = client.get("/api/v1/batches")
    assert batches_resp.status_code == 200
    assert len(batches_resp.get_json()["data"]) == 1

    trainees_resp = client.get(f"/api/v1/batches/{batch_id}/trainees")
    assert trainees_resp.status_code == 200
    assert trainees_resp.get_json()["data"][0]["name"] == "Maya"


def test_batch_validation_and_missing_400_404(client):
    missing_fields = client.post("/api/v1/batches", json={"name": "Incomplete"})
    assert missing_fields.status_code == 400

    bad_date = client.post(
        "/api/v1/batches",
        json={"name": "BadDate", "started_on": "01-12-2026"},
    )
    assert bad_date.status_code == 400

    missing_batch = client.get("/api/v1/batches/99999/trainees")
    assert missing_batch.status_code == 404


def test_unhandled_trainee_error_subclass_500(app, client):
    class UnexpectedTraineeError(TraineeError):
        pass

    @app.route("/api/v1/_boom_custom")
    def _boom_custom():
        raise UnexpectedTraineeError("unexpected domain issue")

    resp = client.get("/api/v1/_boom_custom")
    assert resp.status_code == 500
    assert resp.is_json
    assert resp.get_json()["status"] == "error"


def test_unhandled_exception_returns_json_500(app, client):
    @app.route("/api/v1/_boom")
    def _boom():
        raise RuntimeError("secret stack detail")

    prev_testing = app.config["TESTING"]
    prev_propagate = app.config.get("PROPAGATE_EXCEPTIONS")
    app.config["TESTING"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False
    try:
        resp = client.get("/api/v1/_boom")
    finally:
        app.config["TESTING"] = prev_testing
        app.config["PROPAGATE_EXCEPTIONS"] = prev_propagate

    assert resp.status_code == 500
    assert resp.is_json
    body = resp.get_json()
    assert body["status"] == "error"
    assert "secret stack detail" not in body["message"]


def test_cors_allows_configured_origin_and_blocks_delete_preflight(client):
    allowed = client.get("/api/v1/trainees", headers={"Origin": "http://localhost:5001"})
    assert allowed.status_code == 200
    assert allowed.headers.get("Access-Control-Allow-Origin") == "http://localhost:5001"

    blocked = client.get("/api/v1/trainees", headers={"Origin": "http://evil.example"})
    assert blocked.headers.get("Access-Control-Allow-Origin") is None

    post_preflight = client.options(
        "/api/v1/trainees",
        headers={
            "Origin": "http://localhost:5001",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Content-Type",
        },
    )
    assert "POST" in post_preflight.headers.get("Access-Control-Allow-Methods", "")

    delete_preflight = client.options(
        "/api/v1/trainees/1",
        headers={
            "Origin": "http://localhost:5001",
            "Access-Control-Request-Method": "DELETE",
        },
    )
    assert "DELETE" not in delete_preflight.headers.get("Access-Control-Allow-Methods", "")


# Reflection (Real MySQL test DB vs Day 14 mocked `requests` tests):
# Day 14 mocks verify Python parsing and control flow in isolation without needing a live
# database, making them fast for pure unit logic. Running Flask's `test_client()` against a
# real disposable test database verifies actual SQL generation, UNIQUE/FOREIGN KEY constraint
# enforcement (`IntegrityError` -> 409), session rollback behavior, Flask routing, and JSON
# serialization end to end—bugs that mocked calls would easily miss.
