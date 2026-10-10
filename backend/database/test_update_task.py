from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from backend.database.task_repository import update_task_status


def test_update_task_status():
    # Simulate a task without accessing Neon.
    task = SimpleNamespace(
        id=999,
        status="pending",
        completed_at=None
    )

    # Mock the database session.
    mock_db = MagicMock()

    mock_db.query.return_value.filter.return_value.first.return_value = task

    with patch(
        "backend.database.task_repository.SessionLocal",
        return_value=mock_db
    ):
        result = update_task_status(
            task_id=999,
            status="completed",
            user_id=3
        )

    # Verify the task was updated.
    assert result.status == "completed"
    assert result.completed_at is not None

    # Verify the transaction was committed and session closed.
    mock_db.commit.assert_called_once()
    mock_db.refresh.assert_called_once_with(task)
    mock_db.close.assert_called_once()

    print("Task status update test passed!")
    print("Task status:", result.status)
    print("Database commit verified!")


if __name__ == "__main__":
    test_update_task_status()