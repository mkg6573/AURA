from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.action_executor import execute_action


db = SessionLocal()

try:
    task = db.query(Task).filter(
        Task.user_id == 3,
        Task.status == "pending"
    ).first()

    if task is None:
        print("No pending task found")

    else:
        print("===== BEFORE =====")
        print("Task ID:", task.id)
        print("Task:", task.title)
        print("Duration:", task.duration_minutes)

        result = execute_action(
            task=task,
            action="increase_duration",
            user_id=3
        )

        print("\n===== AFTER =====")
        print(result)

finally:
    db.close()