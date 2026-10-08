from backend.database.connection import SessionLocal
from backend.models.task import Task


if __name__ == "__main__":

    db = SessionLocal()

    try:
        subtasks = (
            db.query(Task)
            .filter(
                Task.user_id == 1,
                Task.parent_task_id.isnot(None)
            )
            .order_by(Task.id)
            .all()
        )

        print("\n===== SUBTASKS =====")

        if not subtasks:
            print("No subtasks found.")

        else:
            for task in subtasks:
                print(
                    f"ID: {task.id} | "
                    f"Parent ID: {task.parent_task_id} | "
                    f"Title: {task.title} | "
                    f"Status: {task.status}"
                )

    finally:
        db.close()