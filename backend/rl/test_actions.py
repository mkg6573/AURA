from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch, MagicMock

from backend.rl.action_executor import execute_action


IST = ZoneInfo("Asia/Kolkata")


def test_schedule_task_action():

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    task = MagicMock()
    task.id = 101
    task.user_id = 3
    task.title = "Study Machine Learning"
    task.duration_minutes = 60
    task.available_time = "2 hours daily"
    task.scheduled_at = None

    updated_task = MagicMock()
    updated_task.id = 101
    updated_task.title = task.title
    updated_task.duration_minutes = 60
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
            "backend.rl.action_executor.update_task_duration",
            return_value=updated_task
        ) as mock_update_duration,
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

    assert result["action"] == "schedule_task"
    assert result["scheduled_at"] == scheduled_time
    assert result["duration_minutes"] == 60
    assert result["daily_available_minutes"] == 120

    assert "Study Machine Learning" in result["message"]

    mock_scheduler.assert_called_once_with(
        duration_minutes=60,
        preferred_hour=18,
        last_scheduled_at=None,
        daily_minutes=120
    )

    mock_conflict_checker.assert_called_once_with(
        user_id=3,
        proposed_start=scheduled_time,
        duration_minutes=60,
        exclude_task_id=101,
        daily_minutes=120
    )

    mock_update_duration.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=60
    )

    mock_save_task.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=scheduled_time
    )

    print("\nSchedule-task action test passed!")


if __name__ == "__main__":
    test_schedule_task_action()