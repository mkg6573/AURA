from fastapi.testclient import TestClient

from backend.main import app, get_current_user
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience
from backend.rl.decision import make_decision

from unittest.mock import patch


def test_full_learning_integration(test_db):

    user_id = 999

    # -----------------------------------------
    # 1. Create a task with an RL action
    # -----------------------------------------

    state = {
        "task_id": 1,
        "task_title": "Study Machine Learning",
        "priority": "medium",
        "status": "pending",
        "deadline": None,
        "available_time": "2 hours",
        "success_rate": 0.0,
        "difficulty": "medium"
    }

    task = Task(
        user_id=user_id,
        title="Study Machine Learning",
        description="Understand ML algorithms",
        status="pending",
        priority="medium",
        difficulty="medium",
        available_time="2 hours",
        duration_minutes=60,
        rl_action="schedule_task",
        rl_state=state
    )

    test_db.add(task)
    test_db.commit()
    test_db.refresh(task)

    task_id = task.id

    # -----------------------------------------
    # 2. Override authentication
    # -----------------------------------------

    app.dependency_overrides[get_current_user] = lambda: user_id

    try:

        client = TestClient(app)

        # -----------------------------------------
        # 3. Submit task outcome
        # -----------------------------------------

        with patch(
            "backend.main.should_reflect",
            return_value=False
        ):

            response = client.post(
                f"/tasks/{task_id}/outcome",
                json={
                    "result": "completed",
                    "feedback": "Successfully completed the task"
                }
            )

        assert response.status_code == 200

        data = response.json()

        # -----------------------------------------
        # 4. Verify API response
        # -----------------------------------------

        assert data["task_id"] == task_id
        assert data["result"] == "completed"
        assert data["reward"] == 1.0
        assert data["rl_action"] == "schedule_task"
        assert data["experience_id"] is not None

        # -----------------------------------------
        # 5. Verify outcome persistence
        # -----------------------------------------

        outcome = test_db.query(TaskOutcome).filter(
            TaskOutcome.user_id == user_id,
            TaskOutcome.task_id == task_id
        ).first()

        assert outcome is not None
        assert outcome.result == "completed"
        assert outcome.reward == 1.0

        # -----------------------------------------
        # 6. Verify task status update
        # -----------------------------------------

        test_db.expire_all()

        saved_task = test_db.query(Task).filter(
            Task.id == task_id,
            Task.user_id == user_id
        ).first()

        assert saved_task.status == "completed"

        # -----------------------------------------
        # 7. Verify RL experience persistence
        # -----------------------------------------

        experience = test_db.query(Experience).filter(
            Experience.id == data["experience_id"]
        ).first()

        assert experience is not None
        assert experience.user_id == user_id
        assert experience.task_id == task_id
        assert experience.action == "schedule_task"
        assert experience.reward == 1.0
        assert experience.outcome_id == outcome.id

        # -----------------------------------------
        # 8. Verify future RL decision
        # -----------------------------------------

        # Disable exploration to test exploitation.
        # AURA should choose the action with the
        # highest learned average reward.

        with patch(
            "backend.rl.decision.calculate_epsilon",
            return_value=0.0
        ):

            decision = make_decision(
                user_id=user_id,
                state=state
            )

        assert decision["action"] == "schedule_task"

        assert (
            decision["action_rewards"]["schedule_task"] == 1.0
        )

        print("\n===== FULL LEARNING INTEGRATION PASSED =====")
        print("Outcome recording: PASSED")
        print("Reward calculation: PASSED")
        print("Task status update: PASSED")
        print("Outcome persistence: PASSED")
        print("Experience persistence: PASSED")
        print("Outcome-experience association: PASSED")
        print("Future RL decision: PASSED")

    finally:
        app.dependency_overrides.pop(get_current_user, None)