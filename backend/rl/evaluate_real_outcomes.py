from collections import defaultdict

from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def evaluate_real_outcomes(user_id: int):
    """
    Read-only evaluation of recorded task outcomes.

    Reports:
    - Overall outcome statistics
    - Average reward by action
    - Average reward by state and action
    - Missing or unsupported action information

    Note:
    Task.rl_action and Task.rl_state represent the values currently
    stored on the task. They may not preserve the original decision
    for every historical record.
    """

    db = SessionLocal()

    try:
        # Retrieve each recorded outcome with its matching user's task.
        records = (
            db.query(TaskOutcome, Task)
            .join(
                Task,
                (Task.id == TaskOutcome.task_id)
                & (Task.user_id == TaskOutcome.user_id),
            )
            .filter(TaskOutcome.user_id == user_id)
            .order_by(TaskOutcome.created_at.asc())
            .all()
        )

        if not records:
            print(f"No recorded outcomes found for user {user_id}.")
            return

        total = len(records)

        outcome_counts = defaultdict(int)
        rewards = []

        action_rewards = defaultdict(list)
        state_action_rewards = defaultdict(
            lambda: defaultdict(list)
        )

        missing_action_count = 0
        invalid_action_count = 0
        missing_state_count = 0
        invalid_state_count = 0

        # Analyze the recorded outcomes.
        for outcome, task in records:
            result = (outcome.result or "").strip().lower()
            outcome_counts[result] += 1

            reward = outcome.reward

            if reward is None:
                continue

            reward = float(reward)
            rewards.append(reward)

            # Use the action and state currently stored on the task.
            action = task.rl_action
            state = task.rl_state

            if not action:
                missing_action_count += 1
                continue

            if action not in ACTIONS:
                invalid_action_count += 1
                continue

            action_rewards[action].append(reward)

            if not isinstance(state, dict) or not state:
                missing_state_count += 1
                continue

            try:
                state_key = get_state_key(state)
            except (AttributeError, TypeError, ValueError):
                invalid_state_count += 1
                continue

            state_action_rewards[state_key][action].append(reward)

        completed = outcome_counts["completed"]
        failed = outcome_counts["failed"]
        skipped = outcome_counts["skipped"]

        # Overall report.
        print("\n===== AURA REAL OUTCOME EVALUATION =====")
        print(f"User ID: {user_id}")
        print(f"Total recorded outcomes: {total}")

        print("\n===== OUTCOME SUMMARY =====")
        print(f"Completed: {completed}")
        print(f"Failed: {failed}")
        print(f"Skipped: {skipped}")

        print(
            "Other or unrecognized results:",
            total - completed - failed - skipped,
        )

        print(f"Completion rate: {completed / total * 100:.2f}%")

        print("\n===== OVERALL REWARD SUMMARY =====")

        if rewards:
            print(f"Outcomes with rewards: {len(rewards)}")
            print(f"Average reward: {sum(rewards) / len(rewards):.3f}")
        else:
            print("No numerical rewards are available.")

        # Action-level comparison.
        print("\n===== ACTION-WISE PERFORMANCE =====")

        if not action_rewards:
            print("No outcomes are linked to valid RL actions.")
        else:
            for action, values in sorted(action_rewards.items()):
                average = sum(values) / len(values)

                print(
                    f"{action:<20} "
                    f"Observations: {len(values):<4} "
                    f"Average reward: {average:.3f}"
                )

        # State-action comparison.
        print("\n===== STATE-ACTION PERFORMANCE =====")

        if not state_action_rewards:
            print("No outcomes have both a valid action and state.")
        else:
            for state_key, actions in sorted(
                state_action_rewards.items()
            ):
                print(f"\nState: {state_key}")

                for action, values in sorted(actions.items()):
                    average = sum(values) / len(values)

                    print(
                        f"  {action:<20} "
                        f"Observations: {len(values):<4} "
                        f"Average reward: {average:.3f}"
                    )

                if len(actions) < 2:
                    print(
                        "  Note: Insufficient observed actions "
                        "for a within-state comparison."
                    )

        # Data-quality summary.
        print("\n===== DATA QUALITY SUMMARY =====")
        print(f"Outcomes missing rewards: {total - len(rewards)}")
        print(f"Outcomes missing actions: {missing_action_count}")
        print(f"Outcomes with unsupported actions: {invalid_action_count}")
        print(f"Outcomes missing usable states: {missing_state_count}")
        print(f"Outcomes with invalid states: {invalid_state_count}")

        print("\n===== INTERPRETATION =====")
        print(
            "These results describe historical observations. "
            "They do not prove that RL caused better task outcomes."
        )
        print(
            "Action and state associations use the task's currently "
            "stored values, which may not preserve historical values."
        )
        print(
            "Small observation counts should not be treated as "
            "strong evidence that an action is superior."
        )

        print("\nEvaluation completed. Database was not modified.")

    finally:
        db.close()


if __name__ == "__main__":
    user_id = int(input("Enter your AURA user ID: "))
    evaluate_real_outcomes(user_id)