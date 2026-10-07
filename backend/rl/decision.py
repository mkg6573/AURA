from backend.rl.policy import choose_action
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def make_decision(
    user_id: int,
    state: dict,
    epsilon: float = 0.1
):
    all_state_rewards = calculate_action_rewards(
        user_id=user_id
    )

    state_key = get_state_key(state)

    action_rewards = all_state_rewards.get(
        state_key,
        {}
    )

    action = choose_action(
        state=state,
        action_rewards=action_rewards,
        epsilon=epsilon
    )

    return {
        "state": state,
        "state_key": state_key,
        "action": action,
        "action_rewards": action_rewards
    }