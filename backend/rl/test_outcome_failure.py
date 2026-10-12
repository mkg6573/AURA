from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine, func
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_experience_failure_rolls_back_outcome():

    user_id = 3
    task_id = 5000

    print("\n===== EXPERIENCE FAILURE ROLLBACK TEST =====")

    # 1. Create an isolated in-memory SQLite database.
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
        # 2. Create the tables needed by this test.
        Task.__table__.create(test_engine)
        TaskOutcome.__table__.create(test_engine)
        Experience.__table__.create(test_engine)

        # 3. Insert a task before making the API request.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="Experience failure test",
                description="Test transaction rollback",
                status="pending",
                priority="medium",
                difficulty="medium",
                available_time="2 hours",
                rl_action="split_task",
            )

            db.add(task)
            db.commit()

        # 4. Override authentication for this test.
        main.app.dependency_overrides[
            main.get_current_user
        ] = lambda: user_id

        try:
            # 5. Simulate failure while recording the RL experience.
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
                        "Simulated experience-saving failure"
                    ),
                ) as mock_learn,
            ):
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

            # 6. Verify the API response.
            print("HTTP status:", response.status_code)
            print("Response:", response.text)

            assert response.status_code == 500

            mock_learn.assert_called_once()

            # 7. Verify the database after rollback.
            with TestSessionLocal() as db:

                saved_task = db.query(Task).filter(
                    Task.id == task_id,
                    Task.user_id == user_id,
                ).first()

                outcome_count = db.query(
                    func.count(TaskOutcome.id)
                ).filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == task_id,
                ).scalar()

                experience_count = db.query(
                    func.count(Experience.id)
                ).filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                ).scalar()

                assert saved_task is not None
                assert saved_task.status == "pending"
                assert outcome_count == 0
                assert experience_count == 0

                print("\n===== DATABASE VERIFICATION =====")
                print("Task status:", saved_task.status)
                print("Saved outcomes:", outcome_count)
                print("Saved experiences:", experience_count)

            print("\nExperience failure rollback test passed!")

        finally:
            main.app.dependency_overrides.pop(
                main.get_current_user,
                None,
            )

    finally:
        test_engine.dispose()


if __name__ == "__main__":
    test_experience_failure_rolls_back_outcome()