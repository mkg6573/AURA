from unittest.mock import MagicMock, patch

from backend.rl.agent import choose_task_action
from backend.rl.action_executor import execute_action
from backend.models.task import Task


def test_rl_decision_to_action_execution():

    user_id = 3

    # ==========================================
    # 1. Create a mock task
    # ==========================================
    task = MagicMock()
    task.id = 501
    task.user_id = user_id
    task.title = "Study Machine Learning"
    task.description = "Revise ML fundamentals"
    task.duration_minutes = 60
    task.priority = "medium"
    task.difficulty = "medium"
    task.status = "pending"
    task.available_time = "2 hours"

    # Simulate the updated task after execution.
    updated_task = MagicMock()
    updated_task.id = task.id
    updated_task.duration_minutes = 90

    # Simulate the RL decision.
    rl_decision = {
        "action": "increase_duration",
        "state": {
            "difficulty": "medium",
            "priority": "medium",
            "available_time": "high",
            "success_rate": 0.5
        },
        "state_key": "medium_medium_high",
        "action_rewards": {
            "increase_duration": 0.8,
            "schedule_task": 0.4
        },
        "epsilon": 0.1,
        "experience_count": 10
    }

    # ==========================================
    # 2. Mock database and RL dependencies
    # ==========================================
    mock_db = MagicMock()

    mock_db.query.return_value.filter.return_value.first.return_value = (
        task
    )

    with (
        patch(
            "backend.rl.agent.SessionLocal",
            return_value=mock_db
        ),
        patch(
            "backend.rl.agent.calculate_success_rate",
            return_value=0.5
        ),
        patch(
            "backend.rl.agent.build_task_state",
            return_value=rl_decision["state"]
        ),
        patch(
            "backend.rl.agent.make_decision",
            return_value=rl_decision
        ) as mock_make_decision,
        patch(
            "backend.rl.action_executor.update_task_duration",
            return_value=updated_task
        ) as mock_update_duration
    ):

        # ==========================================
        # 3. RL agent selects an action
        # ==========================================
        decision = choose_task_action(
            user_id=user_id,
            task=task,
            available_time="2 hours",
            difficulty="medium"
        )

        selected_action = decision["action"]

        print("\n===== RL DECISION =====")
        print("Task:", task.title)
        print("Selected action:", selected_action)
        print("State key:", decision["state_key"])

        # ==========================================
        # 4. Execute the selected RL action
        # ==========================================
        execution_result = execute_action(
            task=task,
            action=selected_action,
            user_id=user_id
        )

        print("\n===== ACTION EXECUTION =====")
        print("Execution result:", execution_result)

        # ==========================================
        # 5. Verify the integration
        # ==========================================

        # RL decision should select the expected action.
        assert selected_action == "increase_duration"

        # The agent should save the selected action.
        assert task.rl_action == "increase_duration"
        mock_db.commit.assert_called_once()

        # The RL decision function should be called.
        mock_make_decision.assert_called_once()

        # The executor should perform the selected action.
        mock_update_duration.assert_called_once_with(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=90
        )

        # Verify the execution result.
        assert execution_result["action"] == "increase_duration"
        assert execution_result["old_duration_minutes"] == 60
        assert execution_result["new_duration_minutes"] == 90

        print("\nRL decision-to-execution integration test passed!")

    # Ensure the database session is closed.
    mock_db.close.assert_called_once()


if __name__ == "__main__":
    test_rl_decision_to_action_execution()