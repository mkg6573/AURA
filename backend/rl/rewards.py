from backend.database.experience_repository import get_experiences
from backend.rl.actions import ACTIONS
from backend.rl.state import get_state_key


def calculate_action_rewards(user_id: int):
    return average_action_rewards(get_experiences(user_id))


def average_action_rewards(experiences):

    state_action_rewards = {}
    state_action_counts = {}

    for experience in experiences:

        # Ignore old/invalid actions
        if experience.action not in ACTIONS:
            continue

        state_key = get_state_key(experience.state)
        action = experience.action
        reward = experience.reward

        if state_key not in state_action_rewards:
            state_action_rewards[state_key] = {}

        if state_key not in state_action_counts:
            state_action_counts[state_key] = {}

        if action not in state_action_rewards[state_key]:
            state_action_rewards[state_key][action] = 0.0
            state_action_counts[state_key][action] = 0

        state_action_rewards[state_key][action] += reward
        state_action_counts[state_key][action] += 1

    for state_key in state_action_rewards:
        for action in state_action_rewards[state_key]:
            state_action_rewards[state_key][action] = (
                state_action_rewards[state_key][action]
                / state_action_counts[state_key][action]
            )

    return state_action_rewards