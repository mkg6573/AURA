from collections import Counter

from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def evaluate_experience_quality(user_id: int):
    db = SessionLocal()

    try:
        experiences = (
            db.query(Experience)
            .filter(Experience.user_id == user_id)
            .order_by(Experience.created_at.asc(), Experience.id.asc())
            .all()
        )

        if not experiences:
            print("No experiences found.")
            return

        valid_actions = Counter()
        invalid_actions = Counter()
        state_counts = Counter()

        for experience in experiences:
            if experience.action in ACTIONS:
                valid_actions[experience.action] += 1
                state_counts[get_state_key(experience.state)] += 1
            else:
                invalid_actions[experience.action] += 1

        print("\n===== AURA EXPERIENCE QUALITY =====")
        print(f"Total experiences: {len(experiences)}")
        print(f"Valid-action experiences: {sum(valid_actions.values())}")
        print(f"Invalid-action experiences: {sum(invalid_actions.values())}")

        print("\n===== VALID ACTION COUNTS =====")
        for action, count in sorted(valid_actions.items()):
            print(f"{action}: {count}")

        print("\n===== INVALID ACTION COUNTS =====")
        if invalid_actions:
            for action, count in sorted(invalid_actions.items()):
                print(f"{action}: {count}")
        else:
            print("None")

        print("\n===== STATE DISTRIBUTION =====")
        for state_key, count in sorted(state_counts.items()):
            print(f"{state_key}: {count}")

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_experience_quality(user_id)