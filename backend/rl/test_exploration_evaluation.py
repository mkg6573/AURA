import random

from backend.rl.actions import ACTIONS
from backend.rl.policy import choose_action, calculate_epsilon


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


def evaluate_policies(trials_per_state=200, experience_count=25):
    random.seed(42)

    random_rewards = []
    greedy_rewards = []
    adaptive_rewards = []

    adaptive_epsilon = calculate_epsilon(experience_count)

    for state_key, true_rewards in TRUE_REWARDS.items():
        learned_rewards = LEARNED_REWARDS[state_key]

        assert set(true_rewards) == set(ACTIONS)
        assert set(learned_rewards) == set(ACTIONS)

        greedy_action = choose_action(
            state={"state_key": state_key},
            action_rewards=learned_rewards,
            epsilon=0.0,
        )

        for _ in range(trials_per_state):
            # Random baseline
            random_action = random.choice(ACTIONS)
            random_rewards.append(true_rewards[random_action])

            # Greedy policy
            greedy_rewards.append(true_rewards[greedy_action])

            # Adaptive epsilon-greedy policy
            adaptive_action = choose_action(
                state={"state_key": state_key},
                action_rewards=learned_rewards,
                epsilon=adaptive_epsilon,
            )
            adaptive_rewards.append(true_rewards[adaptive_action])

    total_trials = len(TRUE_REWARDS) * trials_per_state

    print("\n===== EXPLORATION EVALUATION =====")
    print("States:", len(TRUE_REWARDS))
    print("Trials per state:", trials_per_state)
    print("Total trials per policy:", total_trials)
    print("Simulated experience count:", experience_count)
    print("Adaptive epsilon:", adaptive_epsilon)

    print("\n===== RANDOM BASELINE =====")
    print(f"Average reward: {sum(random_rewards) / total_trials:.3f}")

    print("\n===== GREEDY LEARNED POLICY =====")
    print(f"Average reward: {sum(greedy_rewards) / total_trials:.3f}")

    print("\n===== ADAPTIVE EPSILON-GREEDY POLICY =====")
    print(f"Average reward: {sum(adaptive_rewards) / total_trials:.3f}")

    print("\nExploration evaluation completed!")


if __name__ == "__main__":
    evaluate_policies()