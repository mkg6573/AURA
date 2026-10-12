from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.learning import learn_from_outcome
from backend.rl.rewards import calculate_action_rewards
from backend.rl.decision import make_decision
from backend.rl.state import get_state_key


def test_learning_changes_future_decision():
    user_id = 3

    state = {
        "difficulty": "medium",
        "success_rate": 0.5,
        "available_time": "2 hours every day",
    }

    experiences = []

    def mock_get_experiences(requested_user_id):
        assert requested_user_id == user_id
        return list(experiences)

    def mock_create_experience(
        user_id,
        task_id,
        state,
        action,
        reward,
        db=None,
    ):
        experience = SimpleNamespace(
            id=len(experiences) + 1,
            user_id=user_id,
            task_id=task_id,
            state=state,
            action=action,
            reward=reward,
        )
        experiences.append(experience)
        return experience

    with (
        patch(
            "backend.rl.experience.create_experience",
            side_effect=mock_create_experience,
        ),
        patch(
            "backend.rl.decision.get_experiences",
            side_effect=mock_get_experiences,
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            side_effect=mock_get_experiences,
        ),
        patch(
            "backend.rl.decision.calculate_epsilon",
            return_value=0.0,
        ),
    ):
        learn_from_outcome(
            user_id=user_id,
            task_id=101,
            state=state,
            action="split_task",
            reward=-0.5,
        )

        learn_from_outcome(
            user_id=user_id,
            task_id=102,
            state=state,
            action="schedule_task",
            reward=1.0,
        )

        rewards = calculate_action_rewards(user_id)
        state_key = get_state_key(state)

        assert rewards[state_key]["split_task"] == -0.5
        assert rewards[state_key]["schedule_task"] == 1.0

        decision = make_decision(user_id, state)

        assert decision["action"] == "schedule_task"

        print("Learned rewards:", rewards[state_key])
        print("Selected action:", decision["action"])
        print("Learning-to-decision integration test passed!")