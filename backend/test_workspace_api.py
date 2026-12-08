from datetime import date, timedelta
from unittest.mock import Mock
from uuid import uuid4

from fastapi.testclient import TestClient

from backend.auth.security import create_access_token
from backend.main import app
from backend.models.user import User


def sign_in(db, email):
    user = User(name=email.split("@")[0], email=email, password_hash="unused-in-token-test")
    db.add(user)
    db.commit()
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


def test_mock_plan_adapts_to_feedback_and_is_scoped_to_account(test_db, monkeypatch):
    monkeypatch.setenv("AURA_PLANNER", "mock")
    api = TestClient(app)
    owner = sign_in(test_db, "owner@example.test")
    other = sign_in(test_db, "other@example.test")
    data = {
        "title": "Learn the basics of Python",
        "deadline": str(date.today() + timedelta(days=15)),
        "session_minutes": 45,
        "request_id": str(uuid4()),
    }
    url = "/api/v1/goals"
    response = api.post(url, headers=owner, json=data)
    assert response.status_code == 201
    goal = response.json()
    assert goal["domain"] == "Learning"
    assert [step["duration_minutes"] for step in goal["tasks"]] == [45] * 5
    assert api.post(url, headers=owner, json=data).json()["id"] == goal["id"]
    assert api.get(url, headers=other).json() == []

    task_url = f"{url}/{goal['id']}/tasks/{goal['tasks'][0]['id']}"
    outcome = {"status": "partial", "session_feedback": "too_long", "feedback": "Try a smaller chunk."}
    assert api.patch(task_url, headers=other, json=outcome).status_code == 404
    assert api.patch(task_url, headers=owner, json=outcome).json()["outcome"]["feedback"] == outcome["feedback"]
    assert api.get("/api/v1/reflection", headers=other).json()["observed_tasks"] == 0
    assert api.get("/api/v1/reflection", headers=owner).json()["suggested_minutes"] == 25

    next_plan = api.post(url, headers=owner, json={**data, "request_id": str(uuid4())}).json()
    assert [step["duration_minutes"] for step in next_plan["tasks"]] == [25] * 5


def test_calendar_finalize_requires_the_account_that_started_oauth(test_db, monkeypatch):
    from backend.api import calendar_routes

    monkeypatch.setattr(calendar_routes, "calendar_enabled", lambda: True)
    flow = Mock()
    monkeypatch.setattr(calendar_routes, "get_google_oauth_flow", flow)
    api = TestClient(app)
    sign_in(test_db, "initiator@example.test")
    initiator_id = test_db.query(User).filter_by(email="initiator@example.test").one().id
    other = sign_in(test_db, "another@example.test")
    state = calendar_routes.create_oauth_state(initiator_id)
    response = api.post("/auth/google/finish", headers=other, json={"code": "fake", "state": state})
    assert response.status_code == 403
    flow.assert_not_called()


def test_calendar_task_sync_reuses_the_event_id(test_db, monkeypatch):
    from backend.api import workspace
    from backend.models.google_calendar_connection import GoogleCalendarConnection

    monkeypatch.setenv("AURA_PLANNER", "mock")
    monkeypatch.setattr(workspace, "calendar_enabled", lambda: True)
    sync = Mock(return_value="https://calendar.google.com/calendar/event")
    monkeypatch.setattr(workspace, "sync_calendar_event", sync)
    api = TestClient(app)
    owner = sign_in(test_db, "calendar@example.test")
    goal = api.post(
        "/api/v1/goals",
        headers=owner,
        json={"title": "Build a portfolio", "deadline": str(date.today() + timedelta(days=5))},
    ).json()
    path = f"/api/v1/goals/{goal['id']}/tasks/{goal['tasks'][0]['id']}/calendar"
    assert api.post(path, headers=owner).status_code == 409
    user = test_db.query(User).filter_by(email="calendar@example.test").one()
    test_db.add(GoogleCalendarConnection(user_id=user.id, encrypted_credentials="fixture"))
    test_db.commit()
    assert api.post(path, headers=owner).status_code == 200
    assert api.post(path, headers=owner).status_code == 200
    assert len(sync.call_args_list[0].args[1]) == 32
    assert sync.call_args_list[0].args[1] == sync.call_args_list[1].args[1]


def test_registration_preserves_access_to_legacy_mixed_case_email(test_db):
    from backend.database.user_repository import hash_password

    password = "legacy-test-password"
    test_db.add(User(name="Legacy", email="Owner@example.test", password_hash=hash_password(password)))
    test_db.commit()
    api = TestClient(app)
    assert api.post(
        "/users", json={"name": "Duplicate", "email": "owner@example.test", "password": password},
    ).status_code == 409
    assert api.post(
        "/login", data={"username": "Owner@example.test", "password": password},
    ).status_code == 200
