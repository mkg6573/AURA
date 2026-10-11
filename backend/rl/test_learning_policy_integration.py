from unittest.mock import patch

from backend.rl.decision import make_decision
from backend.rl.actions import ACTIONS


def test_aura_learns_to_prefer_higher_reward_action():
    user_id = 999

    # Use the same state for every experience.
    state = {
        "task_id": 100,
        "task_title": "Prepare for AI exam",
        "priority": "medium",
        "status": "pending",
        "deadline": None,
        "available_time": "2 hours",
        "success_rate": 0.5,
        "difficulty": "medium",
    }

    # Simulate past experiences.
    # schedule_task performed poorly.
    # split_task performed well.
    experiences = []

    for task_id, reward in [
        (1, -0.5),
        (2, -0.4),
        (3, -0.6),
        (4, 0.8),
        (5, 0.9),
        (6, 0.7),
    ]:
        action = (
            "schedule_task"
            if task_id <= 3
            else "split_task"
        )

        experiences.append(
            type(
                "Experience",
                (),
                {
                    "user_id": user_id,
                    "task_id": task_id,
                    "state": state,
                    "action": action,
                    "reward": reward,
                },
            )()
        )

    # Verify the actions exist in AURA's action list.
    assert "schedule_task" in ACTIONS
    assert "split_task" in ACTIONS

    # Supply simulated experiences and disable exploration.
    with (
        patch(
            "backend.rl.decision.get_experiences",
            return_value=experiences,
        ),
        patch(
            "backend.rl.rewards.get_experiences",
            return_value=experiences,
        ),
        patch(
            "backend.rl.decision.calculate_epsilon",
            return_value=0.0,
        ),
    ):
        result = make_decision(
            user_id=user_id,
            state=state,
        )

    print("\n===== RL LEARNING-POLICY TEST =====")
    print("Action rewards:", result["action_rewards"])
    print("Selected action:", result["action"])
    print("Exploration rate:", result["epsilon"])
    print("Experience count:", result["experience_count"])

    assert result["action_rewards"]["schedule_task"] < 0
    assert result["action_rewards"]["split_task"] > 0
    assert result["action"] == "split_task"

    print("\nRL learning-policy integration test passed!")

if __name__ == "__main__":
    test_aura_learns_to_prefer_higher_reward_action()