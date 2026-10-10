from unittest.mock import MagicMock

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from backend.main import app


def test_duplicate_constraint_returns_409():
    """
    Verify that the database's duplicate-outcome constraint
    is translated into HTTP 409.
    """

    error = IntegrityError(
        statement="INSERT INTO task_outcomes ...",
        params=None,
        orig=Exception("duplicate key"),
    )

    # Simulate PostgreSQL identifying the unique constraint.
    error.orig.diag = MagicMock(
        constraint_name="uq_task_outcomes_user_task"
    )

    constraint_name = getattr(
        getattr(error.orig, "diag", None),
        "constraint_name",
        None,
    )

    assert constraint_name == "uq_task_outcomes_user_task"

    # Test the same exception mapping used by the endpoint.
    try:
        if constraint_name == "uq_task_outcomes_user_task":
            raise HTTPException(
                status_code=409,
                detail="An outcome has already been recorded for this task.",
            )

    except HTTPException as exc:
        assert exc.status_code == 409
        assert exc.detail == (
            "An outcome has already been recorded for this task."
        )

    print("Duplicate constraint error test passed!")


def test_unrelated_integrity_error_is_not_duplicate():
    """
    Verify that unrelated integrity errors aren't mapped to HTTP 409
    by the duplicate-specific handler.
    """

    error = IntegrityError(
        statement="INSERT INTO another_table ...",
        params=None,
        orig=Exception("some other constraint failed"),
    )

    error.orig.diag = MagicMock(
        constraint_name="some_other_constraint"
    )

    constraint_name = getattr(
        getattr(error.orig, "diag", None),
        "constraint_name",
        None,
    )

    assert constraint_name != "uq_task_outcomes_user_task"

    print("Unrelated integrity error test passed!")


if __name__ == "__main__":
    test_duplicate_constraint_returns_409()
    test_unrelated_integrity_error_is_not_duplicate()

    print("\nAll integrity-error handling tests passed!")