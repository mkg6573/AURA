from datetime import datetime, timezone

from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.action_executor import execute_action


db = SessionLocal()

try:
    task = db.query(Task).filter(
        Task.id == 25,
        Task.user_id == 3
    ).first()

    if task is None:
        print("Task not found")

    else:
        new_scheduled_time = datetime(
            2026,
            10,
            11,
            20,
            0,
            tzinfo=timezone.utc
        )

        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=3,
            scheduled_at=new_scheduled_time
        )

        print("===== RESCHEDULE EXECUTION =====")
        print(result)

finally:
    db.close()