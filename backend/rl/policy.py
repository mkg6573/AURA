import random

from backend.rl.actions import ACTIONS


def calculate_epsilon(experience_count: int) -> float:
    """Calculate exploration rate based on experience count."""

    if experience_count < 5:
        return 0.5

    if experience_count < 20:
        return 0.2

    return 0.1


def choose_action(
    state: dict,
    action_rewards: dict,
    epsilon: float = 0.1
):
    """Choose an action using epsilon-greedy selection."""

    # Validate exploration rate
    epsilon = max(0.0, min(1.0, epsilon))

    # Explore when no rewards are available
    if not action_rewards:
        return random.choice(ACTIONS)

    # Explore
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # Exploit: choose the action with the highest learned reward
    valid_rewards = {
        action: reward
        for action, reward in action_rewards.items()
        if action in ACTIONS
    }

    if not valid_rewards:
        return random.choice(ACTIONS)

    return max(valid_rewards, key=valid_rewards.get)