from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.learning import learn_from_outcome
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def test_negative_reward_learning():
    user_id = 3
    task_id = 999

    state = {
        "task_id": task_id,
        "task_title": "Test medium task",
        "priority": "medium",
        "status": "pending",
        "deadline": "30 days",
        "available_time": "2 hours",
        "success_rate": 0.5625,
        "difficulty": "medium"
    }

    # Store experiences in memory instead of Neon.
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
            reward=reward
        )

        experiences.append(experience)
        return experience

    with (
        patch(
            "backend.rl.experience.create_experience",
            side_effect=mock_create_experience
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            side_effect=mock_get_experiences
        )
    ):
        experience = learn_from_outcome(
            user_id=user_id,
            task_id=task_id,
            state=state,
            action="split_task",
            reward=-0.5
        )

        print("\n===== NEW LEARNING EXPERIENCE =====")
        print("Experience ID:", experience.id)
        print("Action:", experience.action)
        print("Reward:", experience.reward)

        action_rewards = calculate_action_rewards(
            user_id=user_id
        )

        state_key = get_state_key(state)
        learned_rewards = action_rewards[state_key]

        print("\n===== UPDATED ACTION REWARDS =====")
        print(learned_rewards)

        assert learned_rewards["split_task"] == -0.5

        print("\nNegative-reward learning test passed!")


if __name__ == "__main__":
    test_negative_reward_learning()