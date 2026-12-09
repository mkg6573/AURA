from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import MagicMock, patch

from backend.rl.action_executor import execute_action


IST = ZoneInfo("Asia/Kolkata")


def test_reschedule_executor():

    task = MagicMock()
    task.id = 25
    task.user_id = 3
    task.title = "Master Control Flow Structures"
    task.duration_minutes = 120
    task.available_time = "2 hours daily"
    task.status = "pending"
    task.deadline = None

    task.scheduled_at = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    new_scheduled_time = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    updated_task = MagicMock()
    updated_task.id = task.id
    updated_task.duration_minutes = 120
    updated_task.scheduled_at = new_scheduled_time

    with (
        patch(
            "backend.rl.action_executor.find_available_slot",
            return_value=new_scheduled_time
        ) as mock_conflict_checker,
        patch(
            "backend.rl.action_executor.update_task_duration",
            return_value=updated_task
        ) as mock_update_duration,
        patch(
            "backend.rl.action_executor.schedule_task",
            return_value=updated_task
        ) as mock_schedule_task
    ):

        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=3,
            scheduled_at=new_scheduled_time
        )

    assert result is not None

    assert result["action"] == "reschedule_task"
    assert result["scheduled_at"] == new_scheduled_time
    assert result["duration_minutes"] == 120
    assert result["daily_available_minutes"] == 120

    assert "rescheduled" in result["message"]

    mock_conflict_checker.assert_called_once_with(
        user_id=3,
        proposed_start=new_scheduled_time,
        duration_minutes=120,
        exclude_task_id=25,
        daily_minutes=120
    )

    mock_update_duration.assert_called_once_with(
        task_id=25,
        user_id=3,
        duration_minutes=120
    )

    mock_schedule_task.assert_called_once_with(
        task_id=25,
        user_id=3,
        scheduled_at=new_scheduled_time
    )

    print("\nReschedule executor test passed!")


if __name__ == "__main__":
    test_reschedule_executor()