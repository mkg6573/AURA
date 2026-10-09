from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def test_average_rewards():
    state = {
        "difficulty": "medium",
        "success_rate": 0.8
    }

    experiences = [
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=5.0
        ),
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=3.0
        ),
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=4.0
        )
    ]

    with patch(
        "backend.rl.rewards.get_experiences",
        return_value=experiences
    ):
        result = calculate_action_rewards(user_id=1)

    state_key = get_state_key(state)

    assert result[state_key]["schedule_task"] == 4.0

    print("Average-reward test passed!")


def test_invalid_actions_are_ignored():
    state = {
        "difficulty": "medium",
        "success_rate": 0.8
    }

    experiences = [
        SimpleNamespace(
            state=state,
            action="invalid_action",
            reward=100.0
        ),
        SimpleNamespace(
            state=state,
            action="schedule_task",
            reward=5.0
        )
    ]

    with patch(
        "backend.rl.rewards.get_experiences",
        return_value=experiences
    ):
        result = calculate_action_rewards(user_id=1)

    state_key = get_state_key(state)

    assert "invalid_action" not in result[state_key]
    assert result[state_key]["schedule_task"] == 5.0

    print("Invalid-action reward test passed!")


if __name__ == "__main__":
    test_average_rewards()
    test_invalid_actions_are_ignored()

    print("\nAll reward tests passed!")