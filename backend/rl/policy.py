import random

from backend.rl.actions import ACTIONS


def choose_action(
    state: dict,
    action_rewards: dict,
    epsilon: float = 0.1
):
    """
    Choose an action using epsilon-greedy strategy.

    state:
        Current situation of the user/task.

    action_rewards:
        Previously observed average reward for each action.

    epsilon:
        Probability of exploring a random action.
    """

    # Explore
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # If we don't have previous experience,
    # choose a random action.
    if not action_rewards:
        return random.choice(ACTIONS)

    # Exploit the action with the highest reward.
    return max(
        action_rewards,
        key=action_rewards.get
    )