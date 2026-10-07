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

            # This should come from AURA's Goal Analyzer
            available_time = "2 hours every day"

            # Calculate real success rate
            success_rate = calculate_success_rate(
                user_id=1
            )

            # Build RL state
            state = build_task_state(
                task=task,
                available_time=available_time,
                success_rate=success_rate
            )

            print("\n===== AURA REAL RL STATE =====")

            for key, value in state.items():
                print(f"{key}: {value}")

    finally:
        db.close()