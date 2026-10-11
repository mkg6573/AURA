from collections import defaultdict

from backend.database.connection import SessionLocal
from backend.models.experience import Experience


def evaluate_learning_progress(user_id: int):
    db = SessionLocal()

    try:
        experiences = (
            db.query(Experience)
            .filter(Experience.user_id == user_id)
            .order_by(Experience.created_at.asc(), Experience.id.asc())
            .all()
        )

        if not experiences:
            print(f"No experiences found for user {user_id}.")
            return

        rewards = []
        action_rewards = defaultdict(list)
        state_rewards = defaultdict(list)

        for experience in experiences:
            rewards.append(experience.reward)
            action_rewards[experience.action].append(experience.reward)

            # Convert the state dictionary into a stable grouping key.
            state_key = tuple(
                sorted((experience.state or {}).items())
            )
            state_rewards[state_key].append(experience.reward)

        print("\n===== AURA LEARNING PROGRESS =====")
        print(f"User ID: {user_id}")
        print(f"Total experiences: {len(experiences)}")
        print(f"First experience: {experiences[0].created_at}")
        print(f"Latest experience: {experiences[-1].created_at}")
        print(f"Overall average reward: {sum(rewards) / len(rewards):.3f}")

        # Compare the earlier and later halves of the history.
        midpoint = len(rewards) // 2
        earlier_rewards = rewards[:midpoint]
        later_rewards = rewards[midpoint:]

        print("\n===== REWARD TREND =====")

        if earlier_rewards and later_rewards:
            earlier_avg = sum(earlier_rewards) / len(earlier_rewards)
            later_avg = sum(later_rewards) / len(later_rewards)

            print(f"Earlier half average: {earlier_avg:.3f}")
            print(f"Later half average:   {later_avg:.3f}")
            print(f"Difference:           {later_avg - earlier_avg:+.3f}")
        else:
            print("Not enough experiences to compare two periods.")

        print("\n===== ACTION-WISE REWARDS =====")

        for action, values in sorted(action_rewards.items()):
            average = sum(values) / len(values)
            print(
                f"{action}: average={average:.3f}, "
                f"count={len(values)}"
            )

        print("\n===== STATE-WISE EXPERIENCE COUNTS =====")

        for state, values in sorted(state_rewards.items(), key=str):
            print(f"{dict(state)}: {len(values)} experience(s)")

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_learning_progress(user_id)