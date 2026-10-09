from datetime import datetime, timezone

from backend.database.connection import SessionLocal
from backend.database.task_repository import schedule_task
from backend.models.task import Task


db = SessionLocal()

try:
    task = db.query(Task).filter(
        Task.user_id == 3,
        Task.status == "pending"
    ).first()

    if task is None:
        print("No pending task found")
    else:
        scheduled_time = datetime(
            2026, 10, 10, 18, 0,
            tzinfo=timezone.utc
        )

        updated_task = schedule_task(
            task_id=task.id,
            user_id=3,
            scheduled_at=scheduled_time
        )

        print("===== SCHEDULE TEST =====")
        print("Task ID:", updated_task.id)
        print("Task:", updated_task.title)
        print("Scheduled at:", updated_task.scheduled_at)

finally:
    db.close()