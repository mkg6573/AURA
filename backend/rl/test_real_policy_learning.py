from types import SimpleNamespace
from unittest.mock import patch

import pytest

from backend.rl.rewards import calculate_action_rewards
from backend.rl.policy import choose_action
from backend.rl.actions import ACTIONS


def test_real_policy_learning():

    user_id = 3

    state = {
        "difficulty": "medium",
        "priority": "medium",
        "available_time": "high",
        "success_rate": 0.5
    }

    # Controlled RL experiences.
    experiences = [
        SimpleNamespace(
            user_id=user_id,
            task_id=101,
            state=state.copy(),
            action="schedule_task",
            reward=1.0
        ),
        SimpleNamespace(
            user_id=user_id,
            task_id=102,
            state=state.copy(),
            action="schedule_task",
            reward=1.0
        ),
        SimpleNamespace(
            user_id=user_id,
            task_id=103,
            state=state.copy(),
            action="reschedule_task",
            reward=-1.0
        ),
        SimpleNamespace(
            user_id=user_id,
            task_id=104,
            state=state.copy(),
            action="reschedule_task",
            reward=0.0
        ),
        SimpleNamespace(
            user_id=user_id,
            task_id=105,
            state=state.copy(),
            action="increase_duration",
            reward=0.5
        ),
    ]

    # Execute the actual reward calculation without Neon.
    with patch(
        "backend.rl.rewards.get_experiences",
        return_value=experiences
    ) as mock_get_experiences:

        learned_rewards = calculate_action_rewards(
            user_id=user_id
        )

    mock_get_experiences.assert_called_once()

    assert learned_rewards, (
        "No learned action rewards found."
    )

    comparable_states = []

    for state_key, rewards in learned_rewards.items():

        valid_rewards = {
            action: reward
            for action, reward in rewards.items()
            if action in ACTIONS
        }

        if len(valid_rewards) >= 2:

            comparable_states.append(
                (state_key, valid_rewards)
            )

    assert comparable_states, (
        "No comparable learned actions found."
    )

    selected_state, state_rewards = comparable_states[0]

    # Verify actual average reward calculation.
    assert state_rewards["schedule_task"] == pytest.approx(
        1.0
    )

    assert state_rewards["reschedule_task"] == pytest.approx(
        -0.5
    )

    assert state_rewards["increase_duration"] == pytest.approx(
        0.5
    )

    # Disable exploration for deterministic evaluation.
    selected_action = choose_action(
        state=state,
        action_rewards=state_rewards,
        epsilon=0.0
    )

    expected_action = max(
        state_rewards,
        key=state_rewards.get
    )

    assert selected_action == expected_action
    assert selected_action == "schedule_task"

    print("\n===== RL POLICY EVALUATION =====")
    print("Total experiences:", len(experiences))
    print("State key:", selected_state)
    print("Learned rewards:", state_rewards)
    print("Expected action:", expected_action)
    print("Selected action:", selected_action)

    print("\nPolicy learning test passed!")


if __name__ == "__main__":
    test_real_policy_learning()