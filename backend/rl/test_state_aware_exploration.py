import random
from collections import defaultdict
from statistics import mean


ACTIONS = [
    "schedule_task",
    "split_task",
    "increase_duration",
    "decrease_duration",
    "reschedule_task",
]

# Simulated expected rewards for each state-action combination.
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

EPSILON = 0.1
TRAINING_STEPS = 1000
REPEATS = 100
REWARD_NOISE = 0.25


def select_action(
    state,
    strategy,
    estimates,
    counts,
    rng,
):
    """
    Select an action using either standard or
    state-aware epsilon-greedy exploration.
    """

    state_estimates = estimates[state]
    state_counts = counts[state]

    # Initialize counts for all actions in this state.
    for action in ACTIONS:
        state_counts[action] = state_counts.get(action, 0)

    # Explore when no reward estimates exist.
    if not state_estimates:
        if strategy == "state_aware":
            min_count = min(state_counts.values())

            candidates = [
                action
                for action in ACTIONS
                if state_counts[action] == min_count
            ]

            return rng.choice(candidates)

        return rng.choice(ACTIONS)

    # Explore.
    if rng.random() < EPSILON:
        if strategy == "state_aware":
            # Prioritize actions tried fewer times in this state.
            min_count = min(state_counts.values())

            candidates = [
                action
                for action in ACTIONS
                if state_counts[action] == min_count
            ]

            return rng.choice(candidates)

        return rng.choice(ACTIONS)

    # Exploit: select the action with the highest estimated reward.
    best_reward = max(state_estimates.values())

    best_actions = [
        action
        for action, reward in state_estimates.items()
        if reward == best_reward
    ]

    return rng.choice(best_actions)


def train_policy(strategy, state_sequence, seed):
    rng = random.Random(seed)

    reward_sums = defaultdict(lambda: defaultdict(float))
    counts = defaultdict(lambda: defaultdict(int))
    estimates = defaultdict(dict)

    observed_rewards = []

    for state in state_sequence:
        action = select_action(
            state=state,
            strategy=strategy,
            estimates=estimates,
            counts=counts,
            rng=rng,
        )

        # Simulate a noisy reward around the expected reward.
        expected_reward = TRUE_REWARDS[state][action]

        observed_reward = max(
            -1.0,
            min(1.0, rng.gauss(expected_reward, REWARD_NOISE)),
        )

        observed_rewards.append(observed_reward)

        reward_sums[state][action] += observed_reward
        counts[state][action] += 1

        # Update the average reward estimate.
        estimates[state][action] = (
            reward_sums[state][action]
            / counts[state][action]
        )

    # Evaluate the learned greedy policy against known
    # simulated rewards, without adding exploration.
    final_rewards = []
    correct_actions = 0

    for state, true_action_rewards in TRUE_REWARDS.items():
        state_estimates = estimates[state]

        if not state_estimates:
            continue

        selected_action = max(
            state_estimates,
            key=state_estimates.get,
        )

        selected_reward = true_action_rewards[selected_action]
        best_true_reward = max(true_action_rewards.values())

        final_rewards.append(selected_reward)

        if selected_reward == best_true_reward:
            correct_actions += 1

    return {
        "training_reward": mean(observed_rewards),
        "final_reward": mean(final_rewards),
        "best_action_accuracy": (
            correct_actions / len(TRUE_REWARDS) * 100
        ),
    }


def run_evaluation():
    strategies = {
        "Standard epsilon-greedy": "standard",
        "State-aware exploration": "state_aware",
    }

    results = {
        name: {
            "training_reward": [],
            "final_reward": [],
            "accuracy": [],
        }
        for name in strategies
    }

    states = list(TRUE_REWARDS.keys())

    for repeat in range(REPEATS):
        # Both strategies encounter the same sequence of states.
        state_rng = random.Random(5000 + repeat)

        state_sequence = [
            state_rng.choice(states)
            for _ in range(TRAINING_STEPS)
        ]

        for index, (name, strategy) in enumerate(
            strategies.items()
        ):
            result = train_policy(
                strategy=strategy,
                state_sequence=state_sequence,
                seed=10000 + repeat * 10 + index,
            )

            results[name]["training_reward"].append(
                result["training_reward"]
            )

            results[name]["final_reward"].append(
                result["final_reward"]
            )

            results[name]["accuracy"].append(
                result["best_action_accuracy"]
            )

    print("\n===== STATE-AWARE EXPLORATION EVALUATION =====")
    print(f"Simulated states: {len(TRUE_REWARDS)}")
    print(f"Training steps per run: {TRAINING_STEPS}")
    print(f"Independent runs: {REPEATS}")
    print(f"Exploration rate: {EPSILON}")
    print(f"Reward noise: {REWARD_NOISE}")

    for name in strategies:
        data = results[name]

        print(f"\n===== {name.upper()} =====")
        print(
            "Average training reward: "
            f"{mean(data['training_reward']):.3f}"
        )
        print(
            "Final greedy-policy reward: "
            f"{mean(data['final_reward']):.3f}"
        )
        print(
            "Final best-action accuracy: "
            f"{mean(data['accuracy']):.2f}%"
        )

    standard = results["Standard epsilon-greedy"]
    aware = results["State-aware exploration"]

    print("\n===== COMPARISON =====")
    print(
        "Final reward difference (state-aware - standard): "
        f"{mean(aware['final_reward']) - mean(standard['final_reward']):+.3f}"
    )
    print(
        "Accuracy difference (state-aware - standard): "
        f"{mean(aware['accuracy']) - mean(standard['accuracy']):+.2f} percentage points"
    )

    print("\nEvaluation completed. Production policy unchanged.")



if __name__ == "__main__":
    run_evaluation()