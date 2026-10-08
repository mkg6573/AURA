from backend.rl.policy import choose_action, calculate_epsilon
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key
from backend.database.experience_repository import get_experiences


def make_decision(
    user_id: int,
    state: dict
):
    # Get all previous experiences for this user
    experiences = get_experiences(user_id)

    # Count experiences
    experience_count = len(experiences)

    # Calculate adaptive exploration rate
    epsilon = calculate_epsilon(experience_count)

    # Get learned rewards
    all_state_rewards = calculate_action_rewards(
        user_id=user_id
    )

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