from backend.rl.policy import choose_action
from backend.rl.rewards import calculate_action_rewards


def make_decision(
    user_id: int,
    state: dict,
    epsilon: float = 0.1
):
    """
    Choose an action using the user's
    previous RL experiences.
    """

    action_rewards = calculate_action_rewards(
        user_id=user_id
    )

    action = choose_action(
        state=state,
        action_rewards=action_rewards,
        epsilon=epsilon
    )

    return {
        "state": state,
        "action": action,
        "action_rewards": action_rewards
    }