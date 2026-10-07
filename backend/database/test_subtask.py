from backend.database.task_repository import create_subtask
from backend.database.connection import SessionLocal
from backend.models.task import Task


db = SessionLocal()

try:
    parent_task = db.query(Task).filter(
        Task.user_id == 1,
        Task.parent_task_id == None
    ).first()

finally:
    db.close()


if parent_task is None:
    print("No parent task found")

else:
    subtask = create_subtask(
        user_id=1,
        parent_task_id=parent_task.id,
        title="Test subtask",
        description="This is a test subtask created by AURA."
    )

    if subtask:
        print("\n===== SUBTASK CREATED =====")
        print("Subtask ID:", subtask.id)
        print("Title:", subtask.title)
        print("Parent Task ID:", subtask.parent_task_id)
        print("Status:", subtask.status)
    else:
        print("Parent task not found")