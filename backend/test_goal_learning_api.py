from unittest.mock import Mock, patch

import pytest
from fastapi.testclient import TestClient

from backend.agents.goal_analyzer import GoalInfo
from backend.agents.planner import Plan, Task as PlannedTask
from backend.agents.reflection import Reflection
from backend.main import app
from backend.models.experience import Experience
from backend.models.task import Task


@pytest.fixture
def client(test_db, monkeypatch):
    monkeypatch.setattr("backend.auth.security.SECRET_KEY", "isolated-api-test-secret")
    with TestClient(app) as api:
        yield api


def sign_in(client, email):
    password = "goal-learning-test"
    registered = client.post("/users", json={"name": "Learner", "email": email, "password": password})
    assert registered.status_code == 200, registered.text
    login = client.post("/login", data={"username": email, "password": password})
    assert login.status_code == 200, login.text
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


@pytest.fixture
def models(monkeypatch):
    goal = GoalInfo(goal="Prepare for an exam", deadline="30 days", available_time="2 hours", target="80%")
    plan = Plan(tasks=[
        PlannedTask(title=title, description=title, difficulty="medium")
        for title in ["Review notes", "Solve exercises", "Summarize mistakes", "Practice proofs", "Take a mock exam"]
    ])
    reflection = Reflection(summary="One task completed", strengths=["Followed a schedule"],
                            weaknesses=["Skipped practice"], recommendation="Schedule short practice sessions.")
    models = {schema: Mock() for schema in (GoalInfo, Plan, Reflection)}
    for response in (goal, plan, reflection):
        models[type(response)].invoke.return_value = response
    monkeypatch.setattr("backend.agents.llm.get_structured_model", lambda schema, method: models[schema])
    return models


def test_feedback_changes_next_plan(client, models, test_db):
    owner = sign_in(client, "owner@example.test")
    other = sign_in(client, "other@example.test")
    goal = {"user_input": "Help me score 80% on my exam in 30 days with 2 hours of study a day."}

    with patch("backend.rl.policy.random.choice",
               side_effect=["schedule_task"] + ["decrease_duration"] * 4):
        response = client.post("/goals", json=goal, headers=owner)
    assert response.status_code == 200, response.text
    tasks = response.json()["tasks"]
    assert len(tasks) == 5
    assert all(task["state"]["deadline"] == "30 days" for task in tasks)
    assert all(task["action_rewards"] == {} for task in tasks)
    listed = client.get("/tasks", headers=owner).json()
    assert {task["id"] for task in listed} == {task["id"] for task in tasks}
    assert next(task for task in listed if task["id"] == tasks[0]["id"])["scheduled_at"]
    assert client.get("/tasks", headers=other).json() == []

    first_outcome = f"/tasks/{tasks[0]['id']}/outcome"
    assert client.post(first_outcome, headers=other, json={"result": "completed"}).status_code == 404
    results = ["completed", "failed", "failed", "skipped", "skipped"]
    for task, result in zip(tasks, results, strict=True):
        response = client.post(f"/tasks/{task['id']}/outcome", headers=owner,
                               json={"result": result, "feedback": "time for practice"})
        assert response.status_code == 200, response.text
        assert response.json()["rl_state"] == task["state"]
        assert response.json()["experience_id"] is not None

    assert response.json()["reflection"]["recommendation"] == "Schedule short practice sessions."
    assert client.post(first_outcome, headers=owner, json={"result": "completed"}).status_code == 409
    assert test_db.query(Experience).count() == 5
    assert len(client.get("/outcomes", headers=owner).json()) == 5
    assert client.get("/outcomes", headers=other).json() == []

    # Disable exploration so the next plan must use the recorded rewards.
    with patch("backend.rl.decision.calculate_epsilon", return_value=0.0):
        response = client.post("/goals", headers=owner, json=goal)
    assert response.status_code == 200, response.text
    for task in response.json()["tasks"]:
        assert task["action_rewards"] == {"schedule_task": 1.0, "decrease_duration": -0.75}
        assert task["rl_action"] == "schedule_task"
    assert "Schedule short practice sessions." in models[Plan].invoke.call_args.args[0]

    response = client.post("/goals", headers=other, json=goal)
    assert response.status_code == 200, response.text
    assert all(task["action_rewards"] == {} for task in response.json()["tasks"])
    assert "Schedule short practice sessions." not in models[Plan].invoke.call_args.args[0]


def test_failed_plan_rolls_back_tasks_actions_and_subtasks(client, models, test_db):
    headers = sign_in(client, "retry@example.test")
    goal = {"user_input": "Prepare for an exam"}
    # The first action writes two subtasks before the second action fails.
    with patch("backend.rl.policy.random.choice", side_effect=["split_task", "invalid_action"]):
        with pytest.raises(ValueError, match="Invalid action"):
            client.post("/goals", json=goal, headers=headers)
    assert test_db.query(Task).count() == 0

    with patch("backend.rl.policy.random.choice", return_value="schedule_task"):
        response = client.post("/goals", json=goal, headers=headers)
    assert response.status_code == 200, response.text
    assert len(client.get("/tasks", headers=headers).json()) == 5


def test_unconfigured_model_and_empty_goal(client, monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    headers = sign_in(client, "config@example.test")
    assert client.post("/goals", json={"user_input": " "}, headers=headers).status_code == 422
    response = client.post("/goals", json={"user_input": "Prepare for an exam"}, headers=headers)
    assert response.status_code == 503
    assert "GROQ_API_KEY" in response.json()["detail"]
    assert client.get("/tasks", headers=headers).json() == []
