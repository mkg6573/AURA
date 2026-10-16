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

            outcome = (
                db.query(TaskOutcome)
                .filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == experience.task_id,
                )
                .first()
            )

            print(f"\nExperience ID: {experience.id}")
            print(f"Task ID: {experience.task_id}")
            print(f"Action: {experience.action}")
            print(f"Reward: {experience.reward}")
            print(f"State: {experience.state}")
            print(f"Created at: {experience.created_at}")
            print(f"Matching task exists: {task is not None}")
            print(f"Matching outcome exists: {outcome is not None}")

        # Inspect experiences for tasks with repeated records.
        duplicate_task_ids = [71, 72, 73, 100, 298]

        print("\n===== REPEATED TASK EXPERIENCES =====")

        for task_id in duplicate_task_ids:
            experiences = (
                db.query(Experience)
                .filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                )
                .order_by(Experience.created_at, Experience.id)
                .all()
            )

            if not experiences:
                continue

            print(f"\nTask ID: {task_id}")

            for experience in experiences:
                print(
                    f"  Experience ID: {experience.id}, "
                    f"Action: {experience.action}, "
                    f"Reward: {experience.reward}, "
                    f"Created at: {experience.created_at}"
                )

    finally:
        db.close()


if __name__ == "__main__":
    inspect_suspicious_experiences()