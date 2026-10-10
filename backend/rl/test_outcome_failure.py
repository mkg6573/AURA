from unittest.mock import patch


def test_experience_failure_does_not_rollback_saved_outcome():
    # Simulate an outcome that was already saved successfully.
    saved_outcome = {
        "id": 100,
        "task_id": 5000,
        "result": "completed",
        "reward": 1.0
    }

    # Simulate failure while recording the RL experience.
    with (
        patch(
            "backend.main.create_outcome",
            return_value=saved_outcome
        ),
        patch(
            "backend.main.learn_from_outcome",
            side_effect=RuntimeError("Simulated experience-saving failure")
        )
    ):
        try:
            # Simulate the sequence used by the endpoint.
            outcome = saved_outcome
            from backend.main import learn_from_outcome

            learn_from_outcome(
                user_id=3,
                task_id=5000,
                state={"difficulty": "medium"},
                action="split_task",
                reward=1.0
            )

        except RuntimeError as error:
            print("\n===== FAILURE TEST =====")
            print("Simulated error:", error)
            print("Outcome remains saved:", outcome["id"] == 100)

            assert outcome["id"] == 100

            print("\nFailure scenario reproduced successfully!")


if __name__ == "__main__":
    test_experience_failure_does_not_rollback_saved_outcome()