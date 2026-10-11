from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_outcome_transaction_rollback():

    user_id = 3
    task_id = 370

    print("\n===== OUTCOME TRANSACTION ROLLBACK TEST =====")

    # 1. Create an isolated in-memory SQLite database.
    # Production Neon database is not used by this test.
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

    try:
        # 2. Create the required database tables.
        Task.__table__.create(test_engine)
        TaskOutcome.__table__.create(test_engine)
        Experience.__table__.create(test_engine)

        # 3. Insert a task with an RL action.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="Transaction rollback test",
                description="Test failure during RL experience recording",
                status="pending",
                priority="medium",
                difficulty="medium",
                available_time="2 hours",
                rl_action="schedule_task",
            )

            db.add(task)
            db.commit()

        # 4. Override authentication for this test.
        main.app.dependency_overrides[
            main.get_current_user
        ] = lambda: user_id

        try:
            # 5. Simulate an RL experience recording failure.
            with (
                patch(
                    "backend.main.SessionLocal",
                    TestSessionLocal,
                ),
                patch(
                    "backend.main.calculate_success_rate",
                    return_value=0.5,
                ),
                patch(
                    "backend.main.should_reflect",
                    return_value=False,
                ),
                patch(
                    "backend.main.learn_from_outcome",
                    side_effect=RuntimeError(
                        "Simulated RL experience recording failure"
                    ),
                ) as mock_learn,
            ):

                # Send a real HTTP request through FastAPI.
                with TestClient(
                    main.app,
                    raise_server_exceptions=False,
                ) as client:

                    response = client.post(
                        f"/tasks/{task_id}/outcome",
                        json={
                            "result": "completed",
                            "feedback": "Testing rollback",
                        },
                    )

            # 6. Verify the HTTP response.
            print("HTTP status:", response.status_code)
            print("Response:", response.text)

            assert response.status_code == 500, (
                f"Expected HTTP 500, got {response.status_code}"
            )

            mock_learn.assert_called_once()

            print("Simulated RL failure triggered successfully.")

            # 7. Verify that all database changes were rolled back.
            with TestSessionLocal() as db:

                saved_task = db.query(Task).filter(
                    Task.id == task_id,
                    Task.user_id == user_id,
                ).first()

                outcome_count = db.query(TaskOutcome).filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == task_id,
                ).count()

                experience_count = db.query(Experience).filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                ).count()

                # The original task must remain unchanged.
                assert saved_task is not None
                assert saved_task.status == "pending"

                # No partial outcome or experience should remain.
                assert outcome_count == 0
                assert experience_count == 0

                print("\n===== DATABASE VERIFICATION =====")
                print("Task status:", saved_task.status)
                print("Saved outcomes:", outcome_count)
                print("Saved experiences:", experience_count)

            print("\nTransaction rollback API test passed!")

        finally:
            # Restore the application's authentication configuration.
            main.app.dependency_overrides.pop(
                main.get_current_user,
                None,
            )

    finally:
        # Close the isolated test database.
        test_engine.dispose()


if __name__ == "__main__":
    test_outcome_transaction_rollback()