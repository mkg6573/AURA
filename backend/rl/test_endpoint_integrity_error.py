from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import backend.main as main
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError


def test_endpoint_handles_duplicate_constraint():
    # Create a mock database session.
    db = MagicMock()

    # Simulate an existing task belonging to the user.
    task = SimpleNamespace(
        id=10,
        user_id=3,
        rl_action="schedule_task",
        title="Test AURA task",
        priority="medium",
        status="pending",
        deadline=None,
        available_time="2 hours",
        difficulty="medium",
    )

    # Mock the task query.
    task_query = MagicMock()
    task_query.filter.return_value.first.return_value = task

    # Mock the existing-outcome query.
    outcome_query = MagicMock()
    outcome_query.filter.return_value.first.return_value = None

    db.query.side_effect = [
        task_query,
        outcome_query,
    ]

    # Simulate PostgreSQL's unique-constraint error.
    original_error = Exception("duplicate key violation")
    original_error.diag = SimpleNamespace(
        constraint_name="uq_task_outcomes_user_task"
    )

    integrity_error = IntegrityError(
        statement="INSERT INTO task_outcomes ...",
        params=None,
        orig=original_error,
    )

    # Make the transaction fail at commit time.
    db.commit.side_effect = integrity_error

    fake_outcome = SimpleNamespace(
        id=100,
        task_id=10,
        result="completed",
        feedback="Test",
        reward=1.0,
        completed_at=None,
    )

    fake_experience = SimpleNamespace(
        id=200,
    )

    with (
        patch.object(main, "SessionLocal", return_value=db),
        patch.object(main, "calculate_success_rate", return_value=0.5),
        patch.object(main, "calculate_reward", return_value=1.0),
        patch.object(main, "create_outcome", return_value=fake_outcome),
        patch.object(main, "update_task_status", return_value=task),
        patch.object(
            main,
            "learn_from_outcome",
            return_value=fake_experience,
        ),
    ):
        request = main.OutcomeRequest(
            result="completed",
            feedback="Test",
        )

        try:
            main.record_task_outcome(
                task_id=10,
                request=request,
                current_user_id=3,
            )

            raise AssertionError(
                "Expected HTTPException was not raised"
            )

        except HTTPException as exc:
            assert exc.status_code == 409
            assert exc.detail == (
                "An outcome has already been recorded for this task."
            )

    # Verify transaction safety.
    db.rollback.assert_called_once()
    db.close.assert_called_once()

    # The failed transaction must not reach reflection generation.
    print("HTTP status: 409")
    print("Duplicate constraint handled by the endpoint.")
    print("Transaction rollback verified.")
    print("Database session closure verified.")


if __name__ == "__main__":
    test_endpoint_handles_duplicate_constraint()
    print("\nEndpoint integrity-error test passed!")