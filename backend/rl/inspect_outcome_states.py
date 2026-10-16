from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome


def inspect_outcome_states(user_id: int = 3):
    db = SessionLocal()

    try:
        records = (
            db.query(TaskOutcome, Task)
            .join(
                Task,
                (Task.id == TaskOutcome.task_id)
                & (Task.user_id == TaskOutcome.user_id),
            )
            .filter(TaskOutcome.user_id == user_id)
            .order_by(TaskOutcome.created_at.asc())
            .all()
        )

        print("\n===== OUTCOME STATE AUDIT =====")
        print(f"User ID: {user_id}")
        print(f"Total outcomes: {len(records)}")

        missing_state_count = 0
        available_state_count = 0

        for outcome, task in records:
            state = task.rl_state

            if not isinstance(state, dict) or not state:
                missing_state_count += 1
                state_status = "MISSING"
            else:
                available_state_count += 1
                state_status = "PRESENT"

            print(f"\nOutcome ID: {outcome.id}")
            print(f"Task ID: {task.id}")
            print(f"Result: {outcome.result}")
            print(f"Reward: {outcome.reward}")
            print(f"RL action: {task.rl_action}")
            print(f"RL state status: {state_status}")
            print(f"RL state: {state}")
            print(f"Task created at: {task.created_at}")
            print(f"Outcome created at: {outcome.created_at}")

        print("\n===== SUMMARY =====")
        print(f"States present: {available_state_count}")
        print(f"States missing: {missing_state_count}")

        print("\nRead-only audit completed.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    inspect_outcome_states(user_id)