import random

from backend.rl.actions import ACTIONS


def choose_action(
    state: dict,
    action_rewards: dict,
    epsilon: float = 0.1
):
    """
    Choose an action using epsilon-greedy strategy.

    epsilon:
        Probability of exploration.
    """

    # 1. Exploration
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # 2. No experience for this state
    if not action_rewards:
        return random.choice(ACTIONS)

    # 3. Exploitation
    # Choose the action with the highest learned reward.
    return max(
        action_rewards,
        key=action_rewards.get
    )