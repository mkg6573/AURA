from backend.rl.policy import choose_action, calculate_epsilon
from backend.rl.rewards import average_action_rewards
from backend.rl.state import get_state_key
from backend.database.experience_repository import get_experiences


def make_decision(
    user_id: int,
    state: dict
):
    experiences = get_experiences(user_id)
    return decide_with_history(state, average_action_rewards(experiences), len(experiences))


def decide_with_history(state: dict, all_state_rewards: dict, experience_count: int):
    epsilon = calculate_epsilon(experience_count)
    # Get current state key
    state_key = get_state_key(state)

    # Get rewards for this specific state
    action_rewards = all_state_rewards.get(
        state_key,
        {}
    )

    # Select action using adaptive epsilon
    action = choose_action(
        state=state,
        action_rewards=action_rewards,
        epsilon=epsilon
    )

    return {
        "state": state,
        "state_key": state_key,
        "action": action,
        "action_rewards": action_rewards,
        "epsilon": epsilon,
        "experience_count": experience_count
    }