from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.models.task_outcome import TaskOutcome


def inspect_duplicate_timestamps(user_id: int = 3):
    db = SessionLocal()

    try:
        duplicate_task_ids = [71, 72, 73, 100, 298]

        print("\n===== DUPLICATE EXPERIENCE TIMESTAMP AUDIT =====")
        print(f"User ID: {user_id}")

        for task_id in duplicate_task_ids:
            experiences = (
                db.query(Experience)
                .filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                )
                .order_by(Experience.created_at.asc(), Experience.id.asc())
                .all()
            )

            outcome = (
                db.query(TaskOutcome)
                .filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == task_id,
                )
                .order_by(TaskOutcome.created_at.asc())
                .first()
            )

            print(f"\nTask ID: {task_id}")

            if outcome:
                print(
                    f"Outcome: ID={outcome.id}, "
                    f"result={outcome.result}, "
                    f"reward={outcome.reward}, "
                    f"created_at={outcome.created_at}"
                )
            else:
                print("Outcome: Not found")

            for exp in experiences:
                print(
                    f"  Experience ID={exp.id}, "
                    f"action={exp.action}, "
                    f"reward={exp.reward}, "
                    f"created_at={exp.created_at}"
                )

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    inspect_duplicate_timestamps(user_id)