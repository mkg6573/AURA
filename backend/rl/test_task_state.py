from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.state import build_task_state


if __name__ == "__main__":

    db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.user_id == 1
        ).first()

        if task is None:
            print("No task found for user 1.")
        else:

            state = build_task_state(
                task=task,
                available_time="2 hours",
                success_rate=0.8
            )

            print("\n===== REAL TASK STATE =====")

            for key, value in state.items():
                print(f"{key}: {value}")

    finally:
        db.close()