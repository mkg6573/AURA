from collections import defaultdict

from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def evaluate_state_action_coverage(user_id: int):
    db = SessionLocal()

    try:
        experiences = (
            db.query(Experience)
            .filter(Experience.user_id == user_id)
            .order_by(Experience.created_at.asc(), Experience.id.asc())
            .all()
        )

        coverage = defaultdict(lambda: defaultdict(int))

        for experience in experiences:
            if experience.action not in ACTIONS:
                continue

            state_key = get_state_key(experience.state)
            coverage[state_key][experience.action] += 1

        print("\n===== STATE-ACTION COVERAGE =====")
        print(f"Total valid actions: {len(ACTIONS)}")
        print(f"States observed: {len(coverage)}")

        for state_key in sorted(coverage):
            print(f"\nState: {state_key}")

            for action in ACTIONS:
                count = coverage[state_key].get(action, 0)
                print(f"  {action}: {count}")

            tried_actions = len(coverage[state_key])
            print(
                f"  Actions tried: {tried_actions}/{len(ACTIONS)}"
            )

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_state_action_coverage(user_id)