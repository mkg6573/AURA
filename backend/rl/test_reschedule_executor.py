from datetime import datetime, timezone
from unittest.mock import patch

from backend.models.task import Task
from backend.rl.action_executor import execute_action


def test_reschedule_executor(test_db):
    task = Task(user_id=3, title="Master Control Flow Structures", duration_minutes=120)
    task.scheduled_at = datetime(2026, 10, 13, 12, 30, tzinfo=timezone.utc)
    test_db.add(task)
    test_db.commit()
    scheduled_time = datetime(2026, 10, 19, 14, 0, tzinfo=timezone.utc)

    with patch("backend.rl.action_executor.find_available_slot", return_value=scheduled_time):
        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=task.user_id,
            scheduled_at=scheduled_time,
            db=test_db,
        )

    assert result["scheduled_at"] == scheduled_time
    test_db.commit()
    test_db.refresh(task)
    assert task.scheduled_at == scheduled_time.replace(tzinfo=None)
