from backend.database.connection import SessionLocal
from backend.models.task import Task

from backend.rl.state import build_task_state
from backend.rl.user_stats import calculate_success_rate


if __name__ == "__main__":

    db = SessionLocal()

    try:
        task = db.query(Task).filter(
            Task.user_id == 1
        ).first()

        if task is None:
            print("No task found for user 1.")

        else:

            # Calculate real success rate
            success_rate = calculate_success_rate(
                user_id=1
            )

            # Build RL state
            state = build_task_state(
                task=task,
                available_time="2 hours",
                success_rate=success_rate
            )

            print("\n===== REAL RL STATE =====")

            for key, value in state.items():
                print(f"{key}: {value}")

    finally:
        db.close()