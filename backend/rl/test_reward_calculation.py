from backend.main import calculate_reward


def test_reward_calculation():
    expected_rewards = {
        "completed": 1.0,
        "failed": -1.0,
        "skipped": -0.5,
    }

    for result, expected in expected_rewards.items():
        actual = calculate_reward(result)

        assert actual == expected, (
            f"{result}: expected {expected}, got {actual}"
        )

        print(f"{result}: reward = {actual}")

    print("\nReward calculation test passed!")


if __name__ == "__main__":
    test_reward_calculation()