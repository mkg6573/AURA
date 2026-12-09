from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch, MagicMock

import pytest

from backend.rl.action_executor import execute_action


IST = ZoneInfo("Asia/Kolkata")
MODULE = "backend.rl.action_executor"


# ==========================================
# Common Task Factory
# ==========================================

def make_task(
    task_id=101,
    title="Study Python",
    duration=60,
    available_time="2 hours daily",
    scheduled_at=None
):
    task = MagicMock()

    task.id = task_id
    task.title = title
    task.description = "Study Python fundamentals"
    task.duration_minutes = duration
    task.available_time = available_time
    task.scheduled_at = scheduled_at
    task.user_id = 3
    task.status = "pending"
    task.priority = "medium"
    task.difficulty = "medium"

    return task


# ==========================================
# 1. Schedule Task
# ==========================================

def test_schedule_task_action():

    task = make_task(
        task_id=101,
        title="Study Machine Learning"
    )

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    updated_task = make_task(
        task_id=101,
        scheduled_at=scheduled_time
    )

    with (
        patch(
            f"{MODULE}.choose_schedule_time",
            return_value=scheduled_time
        ) as mock_scheduler,
        patch(
            f"{MODULE}.find_available_slot",
            return_value=scheduled_time
        ) as mock_conflict,
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_duration,
        patch(
            f"{MODULE}.schedule_task",
            return_value=updated_task
        ) as mock_save
    ):

        result = execute_action(
            task=task,
            action="schedule_task",
            user_id=3
        )

    assert result["action"] == "schedule_task"
    assert result["scheduled_at"] == scheduled_time
    assert result["duration_minutes"] == 60
    assert result["daily_available_minutes"] == 120

    mock_scheduler.assert_called_once_with(
        duration_minutes=60,
        preferred_hour=18,
        last_scheduled_at=None,
        daily_minutes=120
    )

    mock_conflict.assert_called_once_with(
        user_id=3,
        proposed_start=scheduled_time,
        duration_minutes=60,
        exclude_task_id=101,
        daily_minutes=120
    )

    mock_duration.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=60
    )

    mock_save.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=scheduled_time
    )


# ==========================================
# 2. Reschedule Task
# ==========================================

def test_reschedule_task_action():

    task = make_task(
        task_id=102,
        title="Revise Deep Learning"
    )

    proposed_time = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    updated_task = make_task(
        task_id=102,
        scheduled_at=proposed_time
    )

    with (
        patch(
            f"{MODULE}.choose_schedule_time",
            return_value=proposed_time
        ),
        patch(
            f"{MODULE}.find_available_slot",
            return_value=proposed_time
        ) as mock_conflict,
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_duration,
        patch(
            f"{MODULE}.schedule_task",
            return_value=updated_task
        ) as mock_save
    ):

        result = execute_action(
            task=task,
            action="reschedule_task",
            user_id=3
        )

    assert result["action"] == "reschedule_task"
    assert result["scheduled_at"] == proposed_time
    assert "rescheduled" in result["message"]

    mock_conflict.assert_called_once_with(
        user_id=3,
        proposed_start=proposed_time,
        duration_minutes=60,
        exclude_task_id=102,
        daily_minutes=120
    )

    mock_duration.assert_called_once_with(
        task_id=102,
        user_id=3,
        duration_minutes=60
    )

    mock_save.assert_called_once_with(
        task_id=102,
        user_id=3,
        scheduled_at=proposed_time
    )


# ==========================================
# 3. Increase Duration
# ==========================================

def test_increase_duration_action():

    task = make_task(
        task_id=103,
        title="Practice Python"
    )

    updated_task = make_task(
        task_id=103,
        duration=90
    )

    with (
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_update,
        patch(
            f"{MODULE}.find_available_slot"
        ) as mock_conflict
    ):

        result = execute_action(
            task=task,
            action="increase_duration",
            user_id=3
        )

    assert result["action"] == "increase_duration"
    assert result["old_duration_minutes"] == 60
    assert result["new_duration_minutes"] == 90
    assert result["scheduled_at"] is None

    mock_update.assert_called_once_with(
        task_id=103,
        user_id=3,
        duration_minutes=90
    )

    mock_conflict.assert_not_called()


# ==========================================
# 4. Decrease Duration
# ==========================================

def test_decrease_duration_action():

    task = make_task(
        task_id=104,
        title="Revise Python"
    )

    updated_task = make_task(
        task_id=104,
        duration=30
    )

    with (
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_update,
        patch(
            f"{MODULE}.find_available_slot"
        ) as mock_conflict
    ):

        result = execute_action(
            task=task,
            action="decrease_duration",
            user_id=3
        )

    assert result["action"] == "decrease_duration"
    assert result["old_duration_minutes"] == 60
    assert result["new_duration_minutes"] == 30
    assert result["scheduled_at"] is None

    mock_update.assert_called_once_with(
        task_id=104,
        user_id=3,
        duration_minutes=30
    )

    mock_conflict.assert_not_called()


# ==========================================
# 5. Split Task
# ==========================================

def test_split_task_action():

    task = make_task(
        task_id=105,
        title="Prepare difficult Python topic"
    )

    task.description = "Study advanced Python concepts"

    subtask1 = make_task(
        task_id=201,
        title="Prepare difficult Python topic - Part 1"
    )

    subtask2 = make_task(
        task_id=202,
        title="Prepare difficult Python topic - Part 2"
    )

    with patch(
        f"{MODULE}.create_subtask",
        side_effect=[subtask1, subtask2]
    ) as mock_create:

        result = execute_action(
            task=task,
            action="split_task",
            user_id=3
        )

    assert result["action"] == "split_task"
    assert len(result["subtasks"]) == 2

    assert result["subtasks"][0] == {
        "id": 201,
        "title": "Prepare difficult Python topic - Part 1"
    }

    assert result["subtasks"][1] == {
        "id": 202,
        "title": "Prepare difficult Python topic - Part 2"
    }

    assert mock_create.call_count == 2

    mock_create.assert_any_call(
        user_id=3,
        parent_task_id=105,
        title="Prepare difficult Python topic - Part 1",
        description=(
            "Preparation and understanding: "
            "Review the requirements for "
            "Study advanced Python concepts. "
            "Identify the necessary concepts, "
            "resources and implementation steps."
        )
    )

    mock_create.assert_any_call(
        user_id=3,
        parent_task_id=105,
        title="Prepare difficult Python topic - Part 2",
        description=(
            "Implementation and verification: "
            "Complete the practical work for "
            "Study advanced Python concepts. "
            "Test the result and review any mistakes."
        )
    )


# ==========================================
# 6. Invalid Action
# ==========================================

def test_invalid_action():

    task = make_task()

    with pytest.raises(
        ValueError,
        match="^Invalid action: invalid_action$"
    ):

        execute_action(
            task=task,
            action="invalid_action",
            user_id=1
        )


# ==========================================
# 7. Missing Task
# ==========================================

def test_missing_task():

    task = make_task(task_id=999)

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    with (
        patch(
            f"{MODULE}.choose_schedule_time",
            return_value=scheduled_time
        ),
        patch(
            f"{MODULE}.find_available_slot",
            return_value=scheduled_time
        ),
        patch(
            f"{MODULE}.update_task_duration",
            return_value=task
        ),
        patch(
            f"{MODULE}.schedule_task",
            return_value=None
        )
    ):

        with pytest.raises(
            ValueError,
            match="^Task not found$"
        ):

            execute_action(
                task=task,
                action="schedule_task",
                user_id=1
            )


# ==========================================
# 8. First Subtask Creation Failure
# ==========================================

def test_failed_subtask_creation():

    task = make_task(task_id=10)

    with patch(
        f"{MODULE}.create_subtask",
        return_value=None
    ) as mock_create:

        with pytest.raises(
            ValueError,
            match="^Failed to create the first subtask$"
        ):

            execute_action(
                task=task,
                action="split_task",
                user_id=1
            )

    assert mock_create.call_count == 1


# ==========================================
# 9. Duration Update Failure
# ==========================================

def test_duration_update_failure():

    task = make_task(task_id=10)

    with patch(
        f"{MODULE}.update_task_duration",
        return_value=None
    ):

        with pytest.raises(
            ValueError,
            match="^Task not found$"
        ):

            execute_action(
                task=task,
                action="increase_duration",
                user_id=1
            )


# ==========================================
# 10. Second Subtask Creation Failure
# ==========================================

def test_second_subtask_creation_failure():

    task = make_task(task_id=10)

    first_subtask = make_task(
        task_id=201,
        title="Study Python - Part 1"
    )

    with patch(
        f"{MODULE}.create_subtask",
        side_effect=[first_subtask, None]
    ) as mock_create:

        with pytest.raises(
            ValueError,
            match="^Failed to create the second subtask$"
        ):

            execute_action(
                task=task,
                action="split_task",
                user_id=1
            )

    assert mock_create.call_count == 2


# ==========================================
# 11. Daily Availability Limit
# ==========================================

def test_daily_availability_limit():

    task = make_task(
        duration=60,
        available_time="30 minutes daily"
    )

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    updated_task = make_task(
        duration=30,
        scheduled_at=scheduled_time
    )

    with (
        patch(
            f"{MODULE}.choose_schedule_time",
            return_value=scheduled_time
        ) as mock_scheduler,
        patch(
            f"{MODULE}.find_available_slot",
            return_value=scheduled_time
        ) as mock_conflict,
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_duration,
        patch(
            f"{MODULE}.schedule_task",
            return_value=updated_task
        )
    ):

        result = execute_action(
            task=task,
            action="schedule_task",
            user_id=3
        )

    assert result["duration_minutes"] == 30
    assert result["daily_available_minutes"] == 30

    mock_scheduler.assert_called_once_with(
        duration_minutes=30,
        preferred_hour=18,
        last_scheduled_at=None,
        daily_minutes=30
    )

    mock_conflict.assert_called_once_with(
        user_id=3,
        proposed_start=scheduled_time,
        duration_minutes=30,
        exclude_task_id=101,
        daily_minutes=30
    )

    mock_duration.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=30
    )


# ==========================================
# 12. Duration Cannot Exceed Availability
# ==========================================

def test_duration_cannot_exceed_availability():

    task = make_task(
        duration=60,
        available_time="1 hour daily"
    )

    updated_task = make_task(duration=60)

    with patch(
        f"{MODULE}.update_task_duration",
        return_value=updated_task
    ) as mock_update:

        result = execute_action(
            task=task,
            action="increase_duration",
            user_id=3
        )

    assert result["old_duration_minutes"] == 60
    assert result["new_duration_minutes"] == 60

    mock_update.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=60
    )


# ==========================================
# 13. Scheduled Duration Conflict Check
# ==========================================

def test_scheduled_duration_conflict_check():

    original_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    new_time = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    task = make_task(
        duration=60,
        scheduled_at=original_time
    )

    updated_task = make_task(
        duration=90,
        scheduled_at=new_time
    )

    with (
        patch(
            f"{MODULE}.find_available_slot",
            return_value=new_time
        ) as mock_conflict,
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_duration,
        patch(
            f"{MODULE}.schedule_task",
            return_value=updated_task
        ) as mock_schedule
    ):

        result = execute_action(
            task=task,
            action="increase_duration",
            user_id=3
        )

    assert result["new_duration_minutes"] == 90
    assert result["scheduled_at"] == new_time

    mock_conflict.assert_called_once_with(
        user_id=3,
        proposed_start=original_time,
        duration_minutes=90,
        exclude_task_id=101,
        daily_minutes=120
    )

    mock_duration.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=90
    )

    mock_schedule.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=new_time
    )


# ==========================================
# 14. Shared Database Session
# ==========================================

def test_shared_database_session():

    task = make_task()

    mock_db = MagicMock()

    scheduled_time = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    updated_task = make_task(
        scheduled_at=scheduled_time
    )

    with (
        patch(
            f"{MODULE}.choose_schedule_time",
            return_value=scheduled_time
        ),
        patch(
            f"{MODULE}.find_available_slot",
            return_value=scheduled_time
        ) as mock_conflict,
        patch(
            f"{MODULE}.update_task_duration",
            return_value=updated_task
        ) as mock_duration,
        patch(
            f"{MODULE}.schedule_task",
            return_value=updated_task
        ) as mock_schedule
    ):

        result = execute_action(
            task=task,
            action="schedule_task",
            user_id=3,
            db=mock_db
        )

    assert result["scheduled_at"] == scheduled_time

    mock_conflict.assert_called_once_with(
        user_id=3,
        proposed_start=scheduled_time,
        duration_minutes=60,
        exclude_task_id=101,
        daily_minutes=120,
        db=mock_db
    )

    mock_duration.assert_called_once_with(
        task_id=101,
        user_id=3,
        duration_minutes=60,
        db=mock_db
    )

    mock_schedule.assert_called_once_with(
        task_id=101,
        user_id=3,
        scheduled_at=scheduled_time,
        db=mock_db
    )

    mock_db.commit.assert_not_called()
    mock_db.close.assert_not_called()