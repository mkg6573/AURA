from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch, MagicMock

from backend.rl.action_executor import execute_action


IST = ZoneInfo("Asia/Kolkata")


def test_schedule_task_action():

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    # Create a mock task.
    task = MagicMock()
    task.id = 101
    task.title = "Study Machine Learning"
    task.duration_minutes = 60

    # Simulate the task returned by the repository.
    updated_task = MagicMock()
    updated_task.id = 101
    updated_task.title = "Study Machine Learning"
    updated_task.scheduled_at = scheduled_time

    with (
        patch(
            "backend.rl.action_executor.choose_schedule_time",
            return_value=scheduled_time
        ) as mock_scheduler,
        patch(
            "backend.rl.action_executor.find_available_slot",
            return_value=scheduled_time
        ) as mock_conflict_checker,
        patch(
            "backend.rl.action_executor.schedule_task",
            return_value=updated_task
        ) as mock_save_task
    ):

        result = execute_action(
            task=task,
            action="schedule_task",
            user_id=3
        )

    # Verify the scheduling action.
    assert result["action"] == "schedule_task"

    assert result["scheduled_at"] == scheduled_time

    assert "Study Machine Learning" in result["message"]

    mock_scheduler.assert_called_once()

    mock_conflict_checker.assert_called_once()

    mock_save_task.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=scheduled_time
    )

    print("Action:", result["action"])
    print("Message:", result["message"])
    print("Scheduled time:", result["scheduled_at"])

    print("\nSchedule-task action test passed!")


if __name__ == "__main__":
    test_schedule_task_action()