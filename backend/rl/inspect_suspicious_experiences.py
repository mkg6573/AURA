from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.models.task_outcome import TaskOutcome
from backend.models.task import Task


def inspect_suspicious_experiences(user_id: int = 3):
    db = SessionLocal()

    try:
        # Inspect the known suspicious experience IDs.
        suspicious_ids = [3, 26]

        print("\n===== SUSPICIOUS EXPERIENCES =====")

        for experience_id in suspicious_ids:
            experience = (
                db.query(Experience)
                .filter(
                    Experience.id == experience_id,
                    Experience.user_id == user_id,
                )
                .first()
            )

            if experience is None:
                print(f"Experience {experience_id}: not found")
                continue

            task = (
                db.query(Task)
                .filter(
                    Task.id == experience.task_id,
                    Task.user_id == user_id,
                )
                .first()
            )

            