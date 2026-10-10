from backend.rl.policy import choose_action


def test_learning_changes_decision():
    # Disable exploration for deterministic results.
    epsilon = 0.0

    # BEFORE learning: split_task has the highest reward.
    rewards_before = {
        "schedule_task": 0.2,
        "split_task": 0.5,
        "reschedule_task": 0.1
    }

    action_before = choose_action(
        state={},
        action_rewards=rewards_before,
        epsilon=epsilon
    )

    print("===== BEFORE LEARNING =====")
    print("Rewards:", rewards_before)
    print("Selected action:", action_before)

    assert action_before == "split_task"

    # AFTER learning: schedule_task now has the highest reward.
    rewards_after = {
        "schedule_task": 0.8,
        "split_task": 0.5,
        "reschedule_task": 0.1
    }

    action_after = choose_action(
        state={},
        action_rewards=rewards_after,
        epsilon=epsilon
    )

    print("\n===== AFTER LEARNING =====")
    print("Rewards:", rewards_after)
    print("Selected action:", action_after)

    assert action_after == "schedule_task"
    assert action_before != action_after

    print("\nLearning changes decision test passed!")


if __name__ == "__main__":
    test_learning_changes_decision()