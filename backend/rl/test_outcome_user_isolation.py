from unittest.mock import MagicMock, patch

from fastapi import HTTPException

import backend.main as main


def test_user_cannot_access_another_users_task_outcome():

    current_user_id = 3
    another_users_task_id = 999

    # Simulate a task query that finds no task belonging
    # to the authenticated user.
    db = MagicMock()
    task_query = MagicMock()

    task_query.filter.return_value.first.return_value = None
    db.query.return_value = task_query

    print("\n===== OUTCOME USER ISOLATION TEST =====")

    with (
        patch("backend.main.SessionLocal", return_value=db),
        patch("backend.main.create_outcome") as mock_create_outcome,
        patch("backend.main.update_task_status") as mock_update_task,
        patch("backend.main.learn_from_outcome") as mock_learn
    ):

        try:
            main.record_task_outcome(
                task_id=another_users_task_id,
                request=main.OutcomeRequest(
                    result="completed",
                    feedback="Testing task ownership"
                ),
                current_user_id=current_user_id
            )

            assert False, "Expected HTTP 404 for inaccessible task"

        except HTTPException as exc:
            print("HTTP status:", exc.status_code)
            print("Error message:", exc.detail)

            assert exc.status_code == 404
            assert exc.detail == "Task not found"

        # No writes should happen for an inaccessible task.
        mock_create_outcome.assert_not_called()
        mock_update_task.assert_not_called()
        mock_learn.assert_not_called()

        # The database session must be rolled back and closed.
        db.rollback.assert_called_once()
        db.close.assert_called_once()

    print("Unauthorized task access was rejected.")
    print("No outcome or RL experience was created.")
    print("\nUser-isolation test passed!")


if __name__ == "__main__":
    test_user_cannot_access_another_users_task_outcome()