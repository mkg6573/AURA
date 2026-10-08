import random

from backend.rl.actions import ACTIONS


def calculate_epsilon(experience_count: int) -> float:
    """
    Calculate exploration rate based on experience count.
    """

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
    # No previous experience for this state
    if not action_rewards:
        return random.choice(ACTIONS)

    # Exploration
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # Exploitation
    return max(action_rewards, key=action_rewards.get)