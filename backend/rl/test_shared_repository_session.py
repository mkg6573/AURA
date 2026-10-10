from unittest.mock import MagicMock, patch

from backend.database.outcome_repository import create_outcome
from backend.database.task_repository import update_task_status
from backend.database.experience_repository import create_experience


def test_repositories_use_shared_session():
    db = MagicMock()

    task = MagicMock()
    task.id = 5000
    task.user_id = 3

    # Test outcome repository.
    db.query.return_value.filter.return_value.first.side_effect = [
        task,  # Task ownership check
        None   # No existing outcome
    ]

    with patch(
        "backend.database.outcome_repository.SessionLocal"
    ) as session_factory:
        outcome = create_outcome(
            user_id=3,
            task_id=5000,
            result="completed",
            reward=1.0,
            db=db
        )

        session_factory.assert_not_called()
        db.commit.assert_not_called()
        db.close.assert_not_called()

    assert outcome is not None

    # Reset the query mock for the task repository.
    db.query.return_value.filter.return_value.first.side_effect = None
    db.query.return_value.filter.return_value.first.return_value = task

    with patch(
        "backend.database.task_repository.SessionLocal"
    ) as session_factory:
        updated_task = update_task_status(
            task_id=5000,
            status="completed",
            user_id=3,
            db=db
        )

        session_factory.assert_not_called()

    assert updated_task.status == "completed"

    # Test experience repository.
    with patch(
        "backend.database.experience_repository.SessionLocal"
    ) as session_factory:
        experience = create_experience(
            user_id=3,
            task_id=5000,
            state={"difficulty": "medium"},
            action="split_task",
            reward=1.0,
            db=db
        )

        session_factory.assert_not_called()

    assert experience is not None

    # No repository should commit independently.
    db.commit.assert_not_called()
    db.close.assert_not_called()

    print("Shared repository session test passed!")
    print("Repositories did not create independent sessions.")
    print("Repositories did not commit independently.")


if __name__ == "__main__":
    test_repositories_use_shared_session()