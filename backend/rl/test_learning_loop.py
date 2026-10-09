from types import SimpleNamespace
from unittest.mock import patch

from backend.rl.decision import make_decision
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def test_learning_loop():
    user_id = 3

    state = {
        "task_id": 5000,
        "task_title": "Learning loop test",
        "priority": "medium",
        "status": "pending",
        "deadline": "30 days",
        "available_time": "2 hours",
        "success_rate": 0.5625,
        "difficulty": "medium"
    }

    # Simulated experiences; no Neon writes.
    simulated_experiences = []

    def mock_get_experiences(requested_user_id):
        assert requested_user_id == user_id
        return list(simulated_experiences)

    def mock_create_experience(
        user_id,
        task_id,
        state,
        action,
        reward
    ):
        experience = SimpleNamespace(
            id=1,
            user_id=user_id,
            task_id=task_id,
            state=state,
            action=action,
            reward=reward
        )

        simulated_experiences.append(experience)
        return experience

    with (
        patch(
            "backend.rl.decision.get_experiences",
            side_effect=mock_get_experiences
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            side_effect=mock_get_experiences
        ),
        patch(
            "backend.rl.experience.create_experience",
            side_effect=mock_create_experience
        ),
        patch(
            "backend.rl.policy.random.random",
            return_value=0.99
        )
    ):
        print("\n===== BEFORE LEARNING =====")

        before = make_decision(
            user_id=user_id,
            state=state
        )

        print("State Key:", before["state_key"])
        print("Learned Rewards:", before["action_rewards"])
        print("Selected Action:", before["action"])

        assert before["action_rewards"] == {}

        print("\n===== RECORD EXPERIENCE =====")

        from backend.rl.learning import learn_from_outcome

        experience = learn_from_outcome(
            user_id=user_id,
            task_id=5000,
            state=state,
            action="split_task",
            reward=1.0
        )

        print("Experience ID:", experience.id)
        print("Action:", experience.action)
        print("Reward:", experience.reward)

        print("\n===== AFTER LEARNING =====")

        after = make_decision(
            user_id=user_id,
            state=state
        )

        print("State Key:", after["state_key"])
        print("Learned Rewards:", after["action_rewards"])
        print("Selected Action:", after["action"])

        assert after["action_rewards"]["split_task"] == 1.0
        assert after["action"] == "split_task"

        print("\nLearning-loop test passed!")


if __name__ == "__main__":
    test_learning_loop()