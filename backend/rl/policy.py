import random

from backend.rl.actions import ACTIONS
from backend.rl.state import state_to_features


def choose_action(
    state: dict,
    action_rewards: dict,
    epsilon: float = 0.1
):
    # Exploration
    if random.random() < epsilon:
        return random.choice(ACTIONS)

    # No previous experience
    if not action_rewards:
        return random.choice(ACTIONS)

    # Convert current state into features
    features = state_to_features(state)

    # For now, use the state features to slightly adjust
    # the learned action reward.
    state_score = sum(features) / len(features)

    action_scores = {}

    for action, reward in action_rewards.items():
        action_scores[action] = reward + state_score * 0.1

    return max(action_scores, key=action_scores.get)