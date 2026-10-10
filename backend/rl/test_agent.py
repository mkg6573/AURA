from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.agent import choose_task_action


def test_choose_task_action():
    # Arrange: create a task-like object without accessing the database.
    task = SimpleNamespace(
        id=101,
        user_id=1,
        title="Test AURA task",
        description="Test task for RL action selection",
        priority="medium",
        status="pending",
        deadline=None,
        available_time="2 hours every day",
        difficulty="medium",
        rl_action=None
    )

    expected_decision = {
        "state": {
            "task_id": 101,
            "task_title": "Test AURA task",
            "priority": "medium",
            "status": "pending",
            "deadline": None,
            "available_time": "2 hours every day",
            "success_rate": 0.6,
            "difficulty": "medium"
        },
        "state_key": "medium_medium_medium",
        "action": "split_task",
        "action_rewards": {"split_task": 1.0},
        "epsilon": 0.1,
        "experience_count": 20
    }

    with (
        patch(
            "backend.rl.agent.calculate_success_rate",
            return_value=0.6
        ),
        patch(
            "backend.rl.agent.make_decision",
            return_value=expected_decision
        ),
        patch(
            "backend.rl.agent.SessionLocal"
        ) as mock_session_local
    ):
        db = mock_session_local.return_value

        db.query.return_value.filter.return_value.first.return_value = (
            SimpleNamespace(id=101, user_id=1, rl_action=None)
        )

        decision = choose_task_action(
            user_id=1,
            task=task,
            available_time="2 hours every day"
        )

        saved_task = db.query.return_value.filter.return_value.first.return_value

        assert decision["action"] == "split_task"
        assert saved_task.rl_action == "split_task"
        db.commit.assert_called_once()
        db.close.assert_called_once()

    print("Action selection test passed!")
    print("Saved RL action test passed!")


if __name__ == "__main__":
    test_choose_task_action()