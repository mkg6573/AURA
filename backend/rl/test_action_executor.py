from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch, MagicMock

from backend.rl.action_executor import execute_action


IST = ZoneInfo("Asia/Kolkata")


def test_schedule_task_action():
    task = MagicMock()
    task.id = 101
    task.title = "Study Machine Learning"
    task.duration_minutes = 60

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    updated_task = MagicMock()
    updated_task.id = 101
    updated_task.title = "Study Machine Learning"
    updated_task.scheduled_at = scheduled_time

    with (
        patch(
            "backend.rl.action_executor.choose_schedule_time",
            return_value=scheduled_time
        ) as mock_scheduler,
        patch(
            "backend.rl.action_executor.find_available_slot",
            return_value=scheduled_time
        ) as mock_conflict_checker,
        patch(
            "backend.rl.action_executor.schedule_task",
            return_value=updated_task
        ) as mock_save_task
    ):
        result = execute_action(
            task=task,
            action="schedule_task",
            user_id=3
        )

    assert result["action"] == "schedule_task"
    assert result["scheduled_at"] == scheduled_time

    mock_scheduler.assert_called_once()
    mock_conflict_checker.assert_called_once()

    mock_save_task.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=scheduled_time
    )

    print("===== EXECUTION RESULT =====")
    print(result)
    print("\nSchedule-task action test passed!")


def test_reschedule_task_action():
    task = MagicMock()
    task.id = 102
    task.title = "Revise Deep Learning"
    task.duration_minutes = 60

    proposed_time = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    updated_task = MagicMock()
    updated_task.id = 102
    updated_task.title = "Revise Deep Learning"
    updated_task.scheduled_at = proposed_time

    with (
        patch(
            "backend.rl.action_executor.choose_schedule_time",
            return_value=proposed_time
        ),
        patch(
            "backend.rl.action_executor.find_available_slot",
            return_value=proposed_time
        ) as mock_conflict_checker,
        patch(
            "backend.rl.action_executor.schedule_task",
            return_value=updated_task
        ) as mock_save_task
    ):
        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=3
        )

    assert result["action"] == "reschedule_task"
    assert result["scheduled_at"] == proposed_time

    mock_conflict_checker.assert_called_once_with(
        user_id=3,
        proposed_start=proposed_time,
        duration_minutes=60,
        exclude_task_id=102
    )

    mock_save_task.assert_called_once_with(
        task_id=102,
        user_id=3,
        scheduled_at=proposed_time
    )

    print("\n===== RESCHEDULE RESULT =====")
    print(result)
    print("\nReschedule-task action test passed!")


def test_increase_duration_action():
    task = MagicMock()
    task.id = 103
    task.title = "Practice Python"
    task.duration_minutes = 60

    updated_task = MagicMock()
    updated_task.id = 103
    updated_task.duration_minutes = 90

    with patch(
        "backend.rl.action_executor.update_task_duration",
        return_value=updated_task
    ) as mock_update:
        result = execute_action(
            task=task,
            action="increase_duration",
            user_id=3
        )

    assert result["old_duration_minutes"] == 60
    assert result["new_duration_minutes"] == 90

    mock_update.assert_called_once_with(
        task_id=103,
        user_id=3,
        duration_minutes=90
    )

    print("\nIncrease-duration test passed!")


def test_decrease_duration_action():
    task = MagicMock()
    task.id = 104
    task.title = "Revise Python"
    task.duration_minutes = 60

    updated_task = MagicMock()
    updated_task.id = 104
    updated_task.duration_minutes = 30

    with patch(
        "backend.rl.action_executor.update_task_duration",
        return_value=updated_task
    ) as mock_update:
        result = execute_action(
            task=task,
            action="decrease_duration",
            user_id=3
        )

    assert result["old_duration_minutes"] == 60
    assert result["new_duration_minutes"] == 30

    mock_update.assert_called_once_with(
        task_id=104,
        user_id=3,
        duration_minutes=30
    )

    print("\nDecrease-duration test passed!")


def test_split_task_action():
    task = MagicMock()
    task.id = 105
    task.title = "Prepare difficult Python topic"
    task.description = "Study advanced Python concepts"

    subtask1 = MagicMock()
    subtask1.id = 201
    subtask1.title = "Prepare difficult Python topic - Part 1"

    subtask2 = MagicMock()
    subtask2.id = 202
    subtask2.title = "Prepare difficult Python topic - Part 2"

    expected_title1 = "Prepare difficult Python topic - Part 1"
    expected_title2 = "Prepare difficult Python topic - Part 2"

    with patch(
        "backend.rl.action_executor.create_subtask",
        side_effect=[subtask1, subtask2]
    ) as mock_create_subtask:
        result = execute_action(
            task=task,
            action="split_task",
            user_id=3
        )

    # Capture values immediately after execute_action returns.
    first_title = result["subtasks"][0]["title"]
    second_title = result["subtasks"][1]["title"]
    result_snapshot = repr(result)

    print("\n===== SPLIT TASK DEBUG =====")
    print("Result type:", type(result))
    print("Result ID:", id(result))
    print("Subtasks type:", type(result["subtasks"]))
    print("Subtasks ID:", id(result["subtasks"]))
    print("Part 1 title:", repr(first_title))
    print("Part 2 title:", repr(second_title))
    print("Complete result snapshot:", result_snapshot)
    print("Complete result now:", repr(result))

    # Verify the returned titles.
    assert first_title == expected_title1, (
        f"First subtask title is incorrect: {first_title!r}"
    )

    assert second_title == expected_title2, (
        f"Second subtask title is incorrect: {second_title!r}"
    )

    # Verify the result has the expected structure.
    assert result["action"] == "split_task"
    assert len(result["subtasks"]) == 2
    assert result["subtasks"][0]["id"] == 201
    assert result["subtasks"][1]["id"] == 202

    # Verify create_subtask was called exactly twice.
    assert mock_create_subtask.call_count == 2

    # Verify the arguments used to create the first subtask.
    mock_create_subtask.assert_any_call(
        user_id=3,
        parent_task_id=105,
        title=expected_title1,
        description="First part of: Study advanced Python concepts"
    )

    # Verify the arguments used to create the second subtask.
    mock_create_subtask.assert_any_call(
        user_id=3,
        parent_task_id=105,
        title=expected_title2,
        description="Second part of: Study advanced Python concepts"
    )

    print("Split-task title verification passed!")
    print("Split-task action test passed!")


def test_invalid_action():
    task = MagicMock()
    task.id = 1
    task.title = "Study Python"

    try:
        execute_action(
            task=task,
            action="invalid_action",
            user_id=1
        )
    except ValueError as e:
        assert str(e) == "Invalid action: invalid_action"
        print("Invalid-action test passed!")
    else:
        raise AssertionError(
            "Expected ValueError for an invalid action"
        )


def test_missing_task():
    task = MagicMock()
    task.id = 999
    task.title = "Non-existent task"
    task.duration_minutes = 60

    with patch(
        "backend.rl.action_executor.schedule_task",
        return_value=None
    ):
        try:
            execute_action(
                task=task,
                action="schedule_task",
                user_id=1
            )
        except ValueError as e:
            assert str(e) == "Task not found"
            print("Missing-task test passed!")
        else:
            raise AssertionError(
                "Expected ValueError for a missing task"
            )


def test_failed_subtask_creation():
    task = MagicMock()
    task.id = 10
    task.title = "Learn Python"
    task.description = "Study Python fundamentals"

    with patch(
        "backend.rl.action_executor.create_subtask",
        return_value=None
    ):
        try:
            execute_action(
                task=task,
                action="split_task",
                user_id=1
            )
        except ValueError as e:
            assert str(e) == "Failed to create the first subtask"
            print("Failed-subtask-creation test passed!")
        else:
            raise AssertionError(
                "Expected ValueError when subtask creation fails"
            )


def test_duration_update_failure():
    task = MagicMock()
    task.id = 10
    task.title = "Study Machine Learning"
    task.duration_minutes = 60

    with patch(
        "backend.rl.action_executor.update_task_duration",
        return_value=None
    ):
        try:
            execute_action(
                task=task,
                action="increase_duration",
                user_id=1
            )
        except ValueError as e:
            assert str(e) == "Task not found"
            print("Duration-update-failure test passed!")
        else:
            raise AssertionError(
                "Expected ValueError when duration update fails"
            )


def test_second_subtask_creation_failure():
    task = MagicMock()
    task.id = 10
    task.title = "Learn Python"
    task.description = "Study Python fundamentals"

    first_subtask = MagicMock()
    first_subtask.id = 101
    first_subtask.title = "Learn Python - Part 1"

    with patch(
        "backend.rl.action_executor.create_subtask",
        side_effect=[first_subtask, None]
    ):
        try:
            execute_action(
                task=task,
                action="split_task",
                user_id=1
            )
        except ValueError as e:
            assert str(e) == "Failed to create the second subtask"
            print("Second-subtask-creation-failure test passed!")
        else:
            raise AssertionError(
                "Expected ValueError when the second subtask fails"
            )


if __name__ == "__main__":
    test_schedule_task_action()
    test_reschedule_task_action()
    test_increase_duration_action()
    test_decrease_duration_action()
    test_split_task_action()
    test_invalid_action()
    test_missing_task()
    test_failed_subtask_creation()
    test_duration_update_failure()
    test_second_subtask_creation_failure()