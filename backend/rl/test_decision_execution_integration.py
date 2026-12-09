from unittest.mock import MagicMock, patch

from backend.rl.agent import choose_task_action
from backend.rl.action_executor import execute_action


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
    task.available_time = "2 hours daily"

    # Explicitly define scheduling state.
    task.scheduled_at = None
    task.rl_action = None
    task.rl_state = None

    # Simulate the updated task after execution.
    updated_task = MagicMock()

    updated_task.id = task.id
    updated_task.user_id = user_id
    updated_task.duration_minutes = 90
    updated_task.scheduled_at = None

    # ==========================================
    # 2. Simulate the RL decision
    # ==========================================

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
    # 3. Mock database and RL dependencies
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
        ) as mock_update_duration,
        patch(
            "backend.rl.action_executor.find_available_slot"
        ) as mock_conflict_checker,
        patch(
            "backend.rl.action_executor.schedule_task"
        ) as mock_schedule_task
    ):

        # ==========================================
        # 4. RL agent selects an action
        # ==========================================

        decision = choose_task_action(
            user_id=user_id,
            task=task,
            available_time="2 hours daily",
            difficulty="medium"
        )

        selected_action = decision["action"]

        print("\n===== RL DECISION =====")
        print("Task:", task.title)
        print("Selected action:", selected_action)
        print("State key:", decision["state_key"])

        # ==========================================
        # 5. Execute the selected RL action
        # ==========================================

        execution_result = execute_action(
            task=task,
            action=selected_action,
            user_id=user_id
        )

        print("\n===== ACTION EXECUTION =====")
        print("Execution result:", execution_result)

        # ==========================================
        # 6. Verify RL decision
        # ==========================================

        assert selected_action == "increase_duration"

        assert decision["state_key"] == (
            "medium_medium_high"
        )

        mock_make_decision.assert_called_once()

        # ==========================================
        # 7. Verify RL state persistence
        # ==========================================

        assert task.rl_action == "increase_duration"

        assert task.rl_state == rl_decision["state"]

        mock_db.commit.assert_called_once()

        # ==========================================
        # 8. Verify action execution
        # ==========================================

        mock_update_duration.assert_called_once_with(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=90
        )

        assert execution_result["action"] == (
            "increase_duration"
        )

        assert execution_result["old_duration_minutes"] == 60

        assert execution_result["new_duration_minutes"] == 90

        assert execution_result["scheduled_at"] is None

        # Duration must respect daily availability.
        assert execution_result["new_duration_minutes"] <= 120

        # ==========================================
        # 9. Verify no unnecessary scheduling
        # ==========================================

        mock_conflict_checker.assert_not_called()

        mock_schedule_task.assert_not_called()

        print(
            "\nRL decision-to-execution "
            "integration test passed!"
        )

    # ==========================================
    # 10. Verify database session cleanup
    # ==========================================

    mock_db.close.assert_called_once()


if __name__ == "__main__":
    test_rl_decision_to_action_execution()