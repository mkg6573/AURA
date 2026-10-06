import random

from backend.rl.actions import ACTIONS

def choose_action(
    action_rewards: dict,
    epsilon: float = 0.1  #10% → Explore , 90% → Exploit
):
    """
    Choose an action using epsilon-greedy strategy.

    epsilon = probability of exploring a random action.
    """

    # Explore
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # Exploit
    if not action_rewards:
        return random.choice(ACTIONS)

    return max(
        action_rewards,
        key=action_rewards.get
    )