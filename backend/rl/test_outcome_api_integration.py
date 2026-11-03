from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main
from backend.database.connection import Base
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome


def test_duplicate_outcome_through_api():

    user_id = 3
    task_id = 368

    # Create an isolated in-memory SQLite database.
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=test_engine,
    )

    # Create only the tables required for this test.
    Task.__table__.create(test_engine)
    TaskOutcome.__table__.create(test_engine)

    # Insert a task and its existing outcome.
    with TestSessionLocal() as db:

        task = Task(
            id=task_id,
            user_id=user_id,
            title="Integration test task",
            status="pending",
            priority="medium",
            difficulty="medium",
            rl_action="schedule_task",
        )

        outcome = TaskOutcome(
            id=33,
            user_id=user_id,
            task_id=task_id,
            result="completed",
            feedback="Existing outcome",
            reward=1.0,
        )

        db.add_all([task, outcome])
        db.commit()

    # Override authentication for this test only.
    main.app.dependency_overrides[main.get_current_user] = (
        lambda: user_id
    )

    try:
        # Redirect the endpoint to our test database.
        with (
            patch(
                "backend.main.SessionLocal",
                TestSessionLocal,
            ),
            patch(
                "backend.main.calculate_success_rate"
            ) as mock_success_rate,
            patch(
                "backend.main.create_outcome"
            ) as mock_create_outcome,
            patch(
                "backend.main.update_task_status"
            ) as mock_update_task,
            patch(
                "backend.main.learn_from_outcome"
            ) as mock_learn,
        ):

            with TestClient(main.app) as client:

                response = client.post(
                    f"/tasks/{task_id}/outcome",
                    json={
                        "result": "completed",
                        "feedback": "Submitting the same outcome again",
                    },
                )

            # Verify the actual HTTP response.
            print("HTTP status:", response.status_code)
            print("Response:", response.json())

            assert response.status_code == 409

            assert response.json()["detail"] == (
                "An outcome has already been recorded "
                "for this task."
            )

            # These operations must not run for a duplicate.
            mock_success_rate.assert_not_called()
            mock_create_outcome.assert_not_called()
            mock_update_task.assert_not_called()
            mock_learn.assert_not_called()

        # Verify the database was not changed.
        with TestSessionLocal() as db:

            outcome_count = db.query(
                func.count(TaskOutcome.id)
            ).filter(
                TaskOutcome.user_id == user_id,
                TaskOutcome.task_id == task_id,
            ).scalar()

            saved_task = db.query(Task).filter(
                Task.id == task_id,
                Task.user_id == user_id,
            ).first()

            assert outcome_count == 1
            assert saved_task.status == "pending"

            print("Saved outcomes:", outcome_count)
            print("Task status:", saved_task.status)

        print("\nAPI duplicate-outcome integration test passed!")

    finally:
        # Restore application state after the test.
        main.app.dependency_overrides.pop(
            main.get_current_user,
            None,
        )

        Base.metadata.clear()
        test_engine.dispose()
        


if __name__ == "__main__":
    test_duplicate_outcome_through_api()