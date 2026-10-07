from backend.database.experience_repository import get_experiences
from backend.rl.actions import ACTIONS


def calculate_action_rewards(user_id: int):
    experiences = get_experiences(user_id)

    action_rewards = {}
    action_counts = {}

    for experience in experiences:

        # Ignore old/invalid actions
        if experience.action not in ACTIONS:
            continue

        action = experience.action
        reward = experience.reward

        if action not in action_rewards:
            action_rewards[action] = 0.0
            action_counts[action] = 0

        action_rewards[action] += reward
        action_counts[action] += 1

    for action in action_rewards:
        action_rewards[action] = (
            action_rewards[action] / action_counts[action]
        )

    return action_rewards