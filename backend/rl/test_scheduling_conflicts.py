from datetime import datetime
from zoneinfo import ZoneInfo
from unittest.mock import patch

from backend.rl.scheduling_conflicts import find_available_slot


IST = ZoneInfo("Asia/Kolkata")


# ==========================================
# Test 1: Rescheduling ignores its own task
# ==========================================
def test_reschedule_ignores_own_task():

    proposed_start = datetime(
        2027, 1, 15, 18, 0, tzinfo=IST
    )

    with patch(
        "backend.rl.scheduling_conflicts.SessionLocal"
    ) as mock_session_local:

        mock_db = mock_session_local.return_value

        # Return no conflicting tasks.
        mock_query = mock_db.query.return_value
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = []

        available_slot = find_available_slot(
            user_id=3,
            proposed_start=proposed_start,
            duration_minutes=60,
            exclude_task_id=10
        )

        # Verify that the task-exclusion filter was applied.
        mock_query.filter.assert_called()

    print("\n--- Self-Conflict Test ---")
    print("Proposed start:", proposed_start)
    print("Available slot:", available_slot)

    assert available_slot == proposed_start

    print("Rescheduling self-conflict test passed!")


# ==========================================
# Test 2: Full study window moves task forward
# ==========================================
def test_full_study_window_moves_task_to_next_day():

    proposed_start = datetime(
        2027, 1, 15, 20, 0, tzinfo=IST
    )

    class ExistingTask:

        def __init__(self, task_id, hour):
            self.id = task_id
            self.user_id = 3
            self.status = "pending"

            self.scheduled_at = datetime(
                2027, 1, 15, hour, 0, tzinfo=IST
            )

            self.duration_minutes = 60

    # Existing tasks occupy:
    # Task A: 8 PM–9 PM
    # Task B: 9 PM–10 PM
    existing_tasks = [
        ExistingTask(101, 20),
        ExistingTask(102, 21)
    ]

    with patch(
        "backend.rl.scheduling_conflicts.SessionLocal"
    ) as mock_session_local:

        mock_db = mock_session_local.return_value

        # Make chained SQLAlchemy filters return the same query.
        mock_query = mock_db.query.return_value
        mock_query.filter.return_value = mock_query
        mock_query.all.return_value = existing_tasks

        available_slot = find_available_slot(
            user_id=3,
            proposed_start=proposed_start,
            duration_minutes=60
        )

    expected = datetime(
        2027, 1, 16, 18, 0, tzinfo=IST
    )

    print("\n--- Full Study-Window Test ---")
    print("Proposed start:", proposed_start)
    print("Available slot:", available_slot)

    assert available_slot == expected, (
        f"Expected {expected}, but got {available_slot}"
    )

    print("Full study-window test passed!")


# ==========================================
# Run all tests
# ==========================================
if __name__ == "__main__":

    test_reschedule_ignores_own_task()

    test_full_study_window_moves_task_to_next_day()

    print("\nAll scheduling conflict tests passed!")