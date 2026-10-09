from backend.rl.policy import calculate_epsilon, choose_action
from backend.rl.actions import ACTIONS


def test_epsilon():
    assert calculate_epsilon(0) == 0.5
    assert calculate_epsilon(4) == 0.5
    assert calculate_epsilon(5) == 0.2
    assert calculate_epsilon(19) == 0.2
    assert calculate_epsilon(20) == 0.1

    print("Epsilon tests passed!")


def test_action_without_rewards():
    action = choose_action(
        state={},
        action_rewards={},
        epsilon=0.1
    )

    assert action in ACTIONS

    print("No-reward action-selection test passed!")


def test_best_reward_action():
    action_rewards = {
        "schedule_task": 2.0,
        "split_task": 5.0,
        "increase_duration": 1.0
    }

    action = choose_action(
        state={},
        action_rewards=action_rewards,
        epsilon=0.0
    )

    assert action == "split_task"

    print("Best-reward action-selection test passed!")


if __name__ == "__main__":
    test_epsilon()
    test_action_without_rewards()
    test_best_reward_action()

    print("\nAll RL policy tests passed!")