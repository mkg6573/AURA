from backend.database.connection import SessionLocal
from backend.models.task import Task
from sqlalchemy import func


if __name__ == "__main__":
    db = SessionLocal()

    try:
        duplicates = (
            db.query(
                Task.title,
                func.count(Task.id).label("count")
            )
            .filter(Task.user_id == 1)
            .group_by(Task.title)
            .having(func.count(Task.id) > 1)
            .order_by(func.count(Task.id).desc())
            .all()
        )

        print("\n===== DUPLICATE TASKS =====")

        if not duplicates:
            print("No duplicate tasks found.")
        else:
            for title, count in duplicates:
                print(f"{count}x | {title}")

    finally:
        db.close()