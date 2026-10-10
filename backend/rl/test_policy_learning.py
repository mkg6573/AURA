from unittest.mock import patch
from backend.rl.policy import choose_action


def test_policy_chooses_best_learned_action():
    state = {
        "difficulty": "medium",
        "success_rate": 0.56,
        "available_time": "2 hours"
    }

    action_rewards = {
        "split_task": 0.5,
        "schedule_task": -0.5,
        "reschedule_task": 0.2
    }

    action = choose_action(
        state=state,
        action_rewards=action_rewards,
        epsilon=0.0
    )

    print("\n===== POLICY LEARNING TEST =====")
    print("Selected action:", action)

    assert action == "split_task"
    print("Policy learning test passed!")


def test_policy_exploration():
    state = {
        "difficulty": "medium",
        "success_rate": 0.56,
        "available_time": "2 hours"
    }

    action_rewards = {
        "split_task": 0.8,
        "schedule_task": 0.2
    }

    with (
        patch("backend.rl.policy.random.random", return_value=0.0),
        patch(
            "backend.rl.policy.random.choice",
            return_value="schedule_task"
        )
    ):
        action = choose_action(
            state=state,
            action_rewards=action_rewards,
            epsilon=1.0
        )

    print("\n===== POLICY EXPLORATION TEST =====")
    print("Selected action:", action)

    assert action == "schedule_task"
    print("Policy exploration test passed!")


if __name__ == "__main__":
    test_policy_chooses_best_learned_action()
    test_policy_exploration()