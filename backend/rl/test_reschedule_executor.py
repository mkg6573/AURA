from datetime import datetime, timezone
from unittest.mock import MagicMock, patch

from backend.rl.action_executor import execute_action

def test_reschedule_executor():
    task = MagicMock()
    task.id = 25
    task.user_id = 3
    task.title = "Master Control Flow Structures"
    task.duration_minutes = 120
    task.available_time = None
    task.status = "pending"
    task.scheduled_at = datetime(
        2026, 10, 13, 12, 30, tzinfo=timezone.utc
    )
    task.deadline = None

    new_scheduled_time = datetime(
        2026, 10, 19, 14, 0, tzinfo=timezone.utc
    )

    with patch(
        "backend.rl.action_executor.find_available_slot",
        return_value=new_scheduled_time,
    ):
        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=3,
            scheduled_at=new_scheduled_time,
        )

    assert result is not None