from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from fastapi import HTTPException

import backend.main as main


def test_duplicate_outcome_is_rejected():

    user_id = 3
    task_id = 368

    # Simulate an existing task with an RL action.
    task = SimpleNamespace(
        id=task_id,
        user_id=user_id,
        rl_action="schedule_task"
    )

    # Simulate an outcome already saved for this task.
    existing_outcome = SimpleNamespace(
        id=33,
        task_id=task_id,
        user_id=user_id,
        result="completed",
        reward=1.0
    )

    # Mock the database session.
    db = MagicMock()

    task_query = MagicMock()
    task_query.filter.return_value.first.return_value = task

    outcome_query = MagicMock()
    outcome_query.filter.return_value.first.return_value = existing_outcome

    # First query finds the task.
    # Second query finds the existing outcome.
    db.query.side_effect = [
        task_query,
        outcome_query
    ]

    print("\n===== DUPLICATE OUTCOME TEST =====")

    with (
        patch("backend.main.SessionLocal", return_value=db),
        patch("backend.main.create_outcome") as mock_create_outcome,
        patch("backend.main.update_task_status") as mock_update_task,
        patch("backend.main.learn_from_outcome") as mock_learn
    ):

        try:
            main.record_task_outcome(
                task_id=task_id,
                request=main.OutcomeRequest(
                    result="completed",
                    feedback="Submitting the same outcome again"
                ),
                current_user_id=user_id
            )

            # The endpoint must reject the duplicate.
            assert False, "Expected HTTP 409 for duplicate outcome"

        except HTTPException as exc:
            print("HTTP status:", exc.status_code)
            print("Error message:", exc.detail)

            assert exc.status_code == 409
            assert (
                exc.detail
                == "An outcome has already been recorded for this task."
            )

        # Verify no write operations were attempted.
        mock_create_outcome.assert_not_called()
        mock_update_task.assert_not_called()
        mock_learn.assert_not_called()

        # Verify the rejected request rolled back and closed the session.
        db.rollback.assert_called_once()
        db.close.assert_called_once()

    print("Duplicate outcome was rejected successfully!")
    print("No new outcome was created.")
    print("Task status was not changed.")
    print("No duplicate RL experience was recorded.")
    print("\nDuplicate-outcome protection test passed!")


if __name__ == "__main__":
    test_duplicate_outcome_is_rejected()