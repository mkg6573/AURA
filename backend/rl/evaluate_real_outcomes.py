from collections import defaultdict

from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome


def evaluate_real_outcomes(user_id: int):
    db = SessionLocal()

    try:
        # Retrieve only outcomes belonging to this user.
        outcomes = (
            db.query(TaskOutcome, Task)
            .join(
                Task,
                (Task.id == TaskOutcome.task_id)
                & (Task.user_id == TaskOutcome.user_id)
            )
            .filter(TaskOutcome.user_id == user_id)
            .order_by(TaskOutcome.created_at.asc())
            .all()
        )

        if not outcomes:
            print(f"No recorded outcomes found for user {user_id}.")
            return

        total = len(outcomes)
        completed = 0
        failed = 0
        skipped = 0

        rewards = []
        action_rewards = defaultdict(list)

        for outcome, task in outcomes:
            result = (outcome.result or "").strip().lower()

            if result == "completed":
                completed += 1
            elif result == "failed":
                failed += 1
            elif result == "skipped":
                skipped += 1

            if outcome.reward is not None:
                rewards.append(outcome.reward)

                if task.rl_action:
                    action_rewards[task.rl_action].append(
                        outcome.reward
                    )

        print("\n===== AURA REAL OUTCOME EVALUATION =====")
        print(f"User ID: {user_id}")
        print(f"Total recorded outcomes: {total}")

        print("\n===== OUTCOME SUMMARY =====")
        print(f"Completed: {completed}")
        print(f"Failed: {failed}")
        print(f"Skipped: {skipped}")
        print(
            f"Completion rate: {completed / total * 100:.2f}%"
        )

        print("\n===== REWARD SUMMARY =====")

        if rewards:
            average_reward = sum(rewards) / len(rewards)
            print(f"Outcomes with rewards: {len(rewards)}")
            print(f"Average reward: {average_reward:.3f}")
        else:
            print("No numerical rewards are available.")

        print("\n===== ACTION-WISE PERFORMANCE =====")

        if action_rewards:
            for action, values in sorted(action_rewards.items()):
                average = sum(values) / len(values)

                print(
                    f"{action}: "
                    f"average reward = {average:.3f}, "
                    f"recorded outcomes = {len(values)}"
                )
        else:
            print("No outcomes are linked to recorded RL actions.")

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_real_outcomes(user_id)