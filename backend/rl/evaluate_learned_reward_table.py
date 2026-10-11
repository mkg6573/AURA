from backend.database.connection import SessionLocal
from backend.models.experience import Experience
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def evaluate_learned_reward_table(user_id: int):
    db = SessionLocal()

    try:
        experiences = (
            db.query(Experience)
            .filter(Experience.user_id == user_id)
            .order_by(Experience.created_at.asc(), Experience.id.asc())
            .all()
        )

        reward_sums = {}
        reward_counts = {}

        for experience in experiences:
            if experience.action not in ACTIONS:
                continue

            state_key = get_state_key(experience.state)
            action = experience.action

            reward_sums.setdefault(state_key, {})
            reward_counts.setdefault(state_key, {})

            reward_sums[state_key][action] = (
                reward_sums[state_key].get(action, 0.0)
                + experience.reward
            )

            reward_counts[state_key][action] = (
                reward_counts[state_key].get(action, 0) + 1
            )

        print("\n===== AURA LEARNED REWARD TABLE =====")

        for state_key in sorted(reward_sums):
            print(f"\nState: {state_key}")

            for action in ACTIONS:
                count = reward_counts[state_key].get(action, 0)

                if count:
                    average = (
                        reward_sums[state_key][action] / count
                    )

                    print(
                        f"  {action}: reward={average:.3f}, "
                        f"experiences={count}"
                    )
                else:
                    print(f"  {action}: no experience")

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_learned_reward_table(user_id)