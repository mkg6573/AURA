from backend.database.connection import SessionLocal
from backend.models.task_outcome import TaskOutcome
from backend.models.reflection import ReflectionRecord


if __name__ == "__main__":

    user_id = 3

    db = SessionLocal()

    try:
        latest_reflection = db.query(
            ReflectionRecord
        ).filter(
            ReflectionRecord.user_id == user_id
        ).order_by(
            ReflectionRecord.created_at.desc()
        ).first()

        print("\n===== LATEST REFLECTION =====")

        if latest_reflection:
            print("Reflection ID:", latest_reflection.id)
            print("Created At:", latest_reflection.created_at)

            new_outcomes = db.query(
                TaskOutcome
            ).filter(
                TaskOutcome.user_id == user_id,
                TaskOutcome.created_at > latest_reflection.created_at
            ).count()

            print("New outcomes since reflection:", new_outcomes)

        else:
            print("No reflection found.")

    finally:
        db.close()