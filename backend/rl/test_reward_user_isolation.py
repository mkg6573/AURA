from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def test_reward_user_isolation():
    state = {
        "difficulty": "medium",
        "success_rate": 0.8,
        "available_time": "2 hours",
    }

    user_1_experiences = [
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=-1.0,
        ),
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=-0.5,
        ),
    ]

    user_2_experiences = [
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=1.0,
        ),
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=1.0,
        ),
    ]

    def get_user_experiences(user_id):
        if user_id == 1:
            return user_1_experiences
        if user_id == 2:
            return user_2_experiences
        return []

    with patch(
        "backend.rl.rewards.get_experiences",
        side_effect=get_user_experiences,
    ):
        user_1_rewards = calculate_action_rewards(user_id=1)
        user_2_rewards = calculate_action_rewards(user_id=2)

    state_key = get_state_key(state)

    user_1_average = user_1_rewards[state_key]["schedule_task"]
    user_2_average = user_2_rewards[state_key]["schedule_task"]

    print("\n===== REWARD USER ISOLATION TEST =====")
    print("User 1 average reward:", user_1_average)
    print("User 2 average reward:", user_2_average)

    assert user_1_average == -0.75
    assert user_2_average == 1.0
    assert user_1_average != user_2_average

    print("\nReward user isolation test passed!")


if __name__ == "__main__":
    test_reward_user_isolation()