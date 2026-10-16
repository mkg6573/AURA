from collections import defaultdict

from backend.database.experience_repository import get_experiences
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def evaluate_real_experiences(user_id: int = 3):
    # 1. Retrieve actual experiences from Neon.
    experiences = get_experiences(user_id)

    if not experiences:
        print("No experiences found for this user.")
        return

    # 2. Collect rewards and observation counts.
    rewards_by_state = defaultdict(lambda: defaultdict(list))
    invalid_count = 0

    for experience in experiences:
        if experience.action not in ACTIONS:
            invalid_count += 1
            continue

        state_key = get_state_key(experience.state)

        rewards_by_state[state_key][experience.action].append(
            float(experience.reward)
        )

    # 3. Display the overall summary.
    print("\n===== AURA REAL RL EVALUATION REPORT =====")
    print("User ID:", user_id)
    print("Total saved experiences:", len(experiences))
    print("Valid experiences:", len(experiences) - invalid_count)
    print("Ignored invalid actions:", invalid_count)
    print("Distinct states:", len(rewards_by_state))

    observed_actions = {
        action
        for actions in rewards_by_state.values()
        for action in actions
    }

    print("Distinct observed actions:", len(observed_actions))

    # 4. Evaluate each state.
    comparable_states = 0
    uniquely_best_states = 0
    tied_best_states = 0

    for state_key, actions in sorted(rewards_by_state.items()):
        print(f"\n--- State: {state_key} ---")

        averages = {}

        for action, rewards in sorted(actions.items()):
            average_reward = sum(rewards) / len(rewards)
            averages[action] = average_reward

            print(
                f"Action: {action:<20} "
                f"Observations: {len(rewards):<4} "
                f"Average reward: {average_reward:.3f}"
            )

        if len(averages) < 2:
            print("Comparison: Insufficient actions for comparison.")
            continue

        comparable_states += 1
        best_reward = max(averages.values())

        best_actions = [
            action
            for action, reward in averages.items()
            if reward == best_reward
        ]

        if len(best_actions) == 1:
            uniquely_best_states += 1
            print("Highest average reward:", best_actions[0])
        else:
            tied_best_states += 1
            print("Tied highest-reward actions:", best_actions)

    # 5. Summarize comparison coverage.
    print("\n===== EVALUATION SUMMARY =====")
    print("States with multiple observed actions:", comparable_states)
    print("States with a unique highest-reward action:", uniquely_best_states)
    print("States with tied highest rewards:", tied_best_states)

    print(
        "\nNote: These are historical reward statistics, "
        "not proof of causal improvement in task completion."
    )


if __name__ == "__main__":
    evaluate_real_experiences()