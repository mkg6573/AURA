import random

from backend.rl.actions import ACTIONS
from backend.rl.policy import choose_action


# True rewards represent the actual simulated performance
# of each action in a particular state.
TRUE_REWARDS = {
    "medium_medium_medium": {
        "schedule_task": 0.2,
        "split_task": 0.8,
        "increase_duration": -0.3,
        "decrease_duration": 0.1,
        "reschedule_task": 0.4,
    },
    "hard_high_high": {
        "schedule_task": 0.3,
        "split_task": 0.8,
        "increase_duration": 0.6,
        "decrease_duration": -0.2,
        "reschedule_task": 0.4,
    },
    "easy_high_low": {
        "schedule_task": 0.4,
        "split_task": 0.2,
        "increase_duration": -0.2,
        "decrease_duration": 0.8,
        "reschedule_task": 0.1,
    },
    "medium_high_medium": {
        "schedule_task": 0.5,
        "split_task": 0.4,
        "increase_duration": 0.1,
        "decrease_duration": 0.2,
        "reschedule_task": 0.7,
    },
    "hard_low_high": {
        "schedule_task": 0.2,
        "split_task": 0.7,
        "increase_duration": 0.4,
        "decrease_duration": -0.2,
        "reschedule_task": 0.3,
    },
}


# Simulated historical average rewards learned by AURA.
# These estimates are intentionally imperfect.
LEARNED_REWARDS = {
    "medium_medium_medium": {
        "schedule_task": 0.2,
        "split_task": 0.7,
        "increase_duration": -0.2,
        "decrease_duration": 0.1,
        "reschedule_task": 0.5,
    },
    "hard_high_high": {
        "schedule_task": 0.2,
        "split_task": 0.5,
        "increase_duration": 0.7,
        "decrease_duration": -0.1,
        "reschedule_task": 0.3,
    },
    "easy_high_low": {
        "schedule_task": 0.5,
        "split_task": 0.1,
        "increase_duration": -0.1,
        "decrease_duration": 0.7,
        "reschedule_task": 0.2,
    },
    "medium_high_medium": {
        "schedule_task": 0.8,
        "split_task": 0.3,
        "increase_duration": 0.0,
        "decrease_duration": 0.1,
        "reschedule_task": 0.6,
    },
    "hard_low_high": {
        "schedule_task": 0.1,
        "split_task": 0.6,
        "increase_duration": 0.5,
        "decrease_duration": -0.1,
        "reschedule_task": 0.2,
    },
}


def evaluate_policy(trials_per_state=200):
    random.seed(42)

    random_rewards = []
    learned_rewards = []

    random_correct = 0
    learned_correct = 0

    total_trials = len(TRUE_REWARDS) * trials_per_state

    for state_key, true_rewards in TRUE_REWARDS.items():
        learned_action_rewards = LEARNED_REWARDS[state_key]

        # Ensure the simulated actions match AURA's real action list.
        assert set(true_rewards) == set(ACTIONS)
        assert set(learned_action_rewards) == set(ACTIONS)

        best_action = max(true_rewards, key=true_rewards.get)

        # Evaluate the learned policy.
        learned_action = choose_action(
            state={"state_key": state_key},
            action_rewards=learned_action_rewards,
            epsilon=0.0,
        )

        learned_reward = true_rewards[learned_action]

        # Evaluate the random baseline across repeated trials.
        for _ in range(trials_per_state):
            random_action = random.choice(ACTIONS)

            random_reward = true_rewards[random_action]
            random_rewards.append(random_reward)

            if random_action == best_action:
                random_correct += 1

            learned_rewards.append(learned_reward)

            if learned_action == best_action:
                learned_correct += 1

    random_average = sum(random_rewards) / len(random_rewards)
    learned_average = sum(learned_rewards) / len(learned_rewards)

    random_accuracy = random_correct / total_trials * 100
    learned_accuracy = learned_correct / total_trials * 100

    print("\n===== AURA RL POLICY EVALUATION =====")
    print("States evaluated:", len(TRUE_REWARDS))
    print("Trials per state:", trials_per_state)
    print("Total trials:", total_trials)

    print("\n===== RANDOM BASELINE =====")
    print(f"Average reward: {random_average:.3f}")
    print(f"Best-action accuracy: {random_accuracy:.2f}%")

    print("\n===== AURA LEARNED POLICY =====")
    print(f"Average reward: {learned_average:.3f}")
    print(f"Best-action accuracy: {learned_accuracy:.2f}%")

    improvement = learned_average - random_average

    print("\n===== COMPARISON =====")
    print(f"Average reward improvement: {improvement:.3f}")

    if improvement > 0:
        print("Result: Learned policy outperformed the random baseline.")
    elif improvement < 0:
        print("Result: Learned policy underperformed the random baseline.")
    else:
        print("Result: Both policies achieved the same average reward.")

    print("\nPolicy evaluation completed!")


if __name__ == "__main__":
    evaluate_policy()