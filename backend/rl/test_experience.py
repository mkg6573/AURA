from unittest.mock import patch, MagicMock

from backend.rl.experience import record_experience


def test_record_experience():
    mock_experience = MagicMock()
    mock_experience.user_id = 1
    mock_experience.task_id = 101
    mock_experience.action = "schedule_task"
    mock_experience.reward = 5.0

    state = {
        "difficulty": "medium",
        "success_rate": 0.8
    }

    with patch(
        "backend.rl.experience.create_experience",
        return_value=mock_experience
    ) as mock_create:

        result = record_experience(
            user_id=1,
            task_id=101,
            state=state,
            action="schedule_task",
            reward=5.0
        )

    # Verify the experience was created with the correct data.
    mock_create.assert_called_once_with(
        user_id=1,
        task_id=101,
        state=state,
        action="schedule_task",
        reward=5.0,
        db=None
    )

    assert result is mock_experience

    print("Experience-recording test passed!")


if __name__ == "__main__":
    test_record_experience()
    print("All experience tests passed!")