from collections import Counter

from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.models.task_outcome import TaskOutcome
from backend.models.task import Task
from backend.rl.actions import ACTIONS


def audit_experience_outcomes(user_id: int = 3):
    db = SessionLocal()

    try:
        # Retrieve experiences for this user.
        experiences = (
            db.query(Experience)
            .filter(Experience.user_id == user_id)
            .order_by(Experience.task_id, Experience.id)
            .all()
        )

        # Retrieve outcomes for this user.
        outcomes = (
            db.query(TaskOutcome)
            .filter(TaskOutcome.user_id == user_id)
            .all()
        )

        # Retrieve tasks belonging to this user.
        tasks = (
            db.query(Task)
            .filter(Task.user_id == user_id)
            .all()
        )

        outcome_task_ids = {
            outcome.task_id for outcome in outcomes
        }

        task_ids = {task.id for task in tasks}

        experience_counts = Counter(
            experience.task_id
            for experience in experiences
        )

        invalid_experiences = [
            experience
            for experience in experiences
            if experience.action not in ACTIONS
        ]

        experiences_without_outcomes = [
            experience
            for experience in experiences
            if experience.task_id not in outcome_task_ids
        ]

        experiences_without_tasks = [
            experience
            for experience in experiences
            if experience.task_id not in task_ids
        ]

        print("\n===== AURA EXPERIENCE-OUTCOME AUDIT =====")
        print("User ID:", user_id)
        print("Total experiences:", len(experiences))
        print("Total outcomes:", len(outcomes))
        print("Total tasks:", len(tasks))
        print(
            "Distinct task IDs in experiences:",
            len(experience_counts),
        )

        print("\n===== MULTIPLE EXPERIENCES PER TASK =====")

        duplicates = {
            task_id: count
            for task_id, count in experience_counts.items()
            if count > 1
        }

        if duplicates:
            for task_id, count in sorted(duplicates.items()):
                print(f"Task {task_id}: {count} experiences")
        else:
            print("No repeated task IDs found.")

        print("\n===== INVALID ACTIONS =====")

        if invalid_experiences:
            for experience in invalid_experiences:
                print(
                    f"Experience ID: {experience.id}, "
                    f"Task ID: {experience.task_id}, "
                    f"Action: {experience.action!r}, "
                    f"Reward: {experience.reward}"
                )
        else:
            print("None")

        print("\n===== EXPERIENCES WITHOUT OUTCOMES =====")

        if experiences_without_outcomes:
            for experience in experiences_without_outcomes:
                print(
                    
                    f"Experience ID: {experience.id}, "
                    f"Task ID: {experience.task_id}, "
                    f"Action: {experience.action}"
                )
        else:
            print("None")

        print("\n===== EXPERIENCES WITHOUT MATCHING TASKS =====")

        if experiences_without_tasks:
            for experience in experiences_without_tasks:
                print(
                    f"Experience ID: {experience.id}, "
                    f"Task ID: {experience.task_id}"
                )
        else:
            print("None")

        print("\nAudit completed. No database records were modified.")

    finally:
        db.close()


if __name__ == "__main__":
    audit_experience_outcomes()