from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


if __name__ == "__main__":
    db = SessionLocal()

    try:
        tasks = db.query(Task).filter(
            Task.user_id == 1
        ).order_by(Task.id).all()

        print("\n===== TASK HISTORY =====")

        for task in tasks:
            outcomes = db.query(TaskOutcome).filter(
                TaskOutcome.task_id == task.id,
                TaskOutcome.user_id == 1
            ).count()

            experiences = db.query(Experience).filter(
                Experience.task_id == task.id,
                Experience.user_id == 1
            ).count()

            if task.status != "pending" or outcomes > 0 or experiences > 0:
                print(
                    f"ID: {task.id} | "
                    f"Status: {task.status} | "
                    f"Outcomes: {outcomes} | "
                    f"Experiences: {experiences} | "
                    f"Title: {task.title}"
                )

    finally:
        db.close()