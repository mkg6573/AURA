from backend.database.connection import SessionLocal
from backend.models.task import Task


db = SessionLocal()

try:
    task = db.query(Task).filter(
        Task.user_id == 3,
        Task.status == "pending",
        Task.rl_action == "split_task"
    ).first()

    if task:
        print("ID:", task.id)
        print("Title:", task.title)
        print("Difficulty:", task.difficulty)
        print("Available time:", task.available_time)
    else:
        print("No pending split_task found")

finally:
    db.close()