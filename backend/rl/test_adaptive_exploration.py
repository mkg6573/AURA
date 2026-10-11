from backend.rl.policy import calculate_epsilon


def test_adaptive_exploration():

    test_cases = [
        (0, 0.5),
        (1, 0.5),
        (4, 0.5),
        (5, 0.2),
        (10, 0.2),
        (19, 0.2),
        (20, 0.1),
        (50, 0.1),
        (100, 0.1),
    ]

    print("\n===== ADAPTIVE EXPLORATION TEST =====")

    for experience_count, expected_epsilon in test_cases:
        actual_epsilon = calculate_epsilon(experience_count)

        print(
            f"Experiences: {experience_count:3} | "
            f"Expected epsilon: {expected_epsilon:.1f} | "
            f"Actual epsilon: {actual_epsilon:.1f}"
        )

        assert actual_epsilon == expected_epsilon, (
            f"Failed for experience_count={experience_count}"
        )

    print("\nAdaptive exploration test passed!")


if __name__ == "__main__":
    test_adaptive_exploration()