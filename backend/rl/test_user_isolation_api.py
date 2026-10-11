from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_user_cannot_access_another_users_task():

    owner_id = 3
    other_user_id = 4
    task_id = 371

    print("\n===== USER ISOLATION API TEST =====")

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
        # 2. Create the required tables.
        Task.__table__.create(test_engine)
        TaskOutcome.__table__.create(test_engine)
        Experience.__table__.create(test_engine)

        # 3. Create a task owned by User A.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=owner_id,
                title="User isolation test task",
                description="This task belongs to User A",
                status="pending",
                priority="medium",
                difficulty="medium",
                available_time="2 hours",
                rl_action="schedule_task",
            )

            db.add(task)
            db.commit()

        # 4. Authenticate the request as User B.
        main.app.dependency_overrides[
            main.get_current_user
        ] = lambda: other_user_id

        try:
            # Redirect database access to isolated SQLite.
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

                # Send a real HTTP request as User B.
                with TestClient(main.app) as client:
                    response = client.post(
                        f"/tasks/{task_id}/outcome",
                        json={
                            "result": "completed",
                            "feedback": "Attempt by another user",
                        },
                    )

            # 5. Verify that access is rejected.
            print("HTTP status:", response.status_code)
            print("Response:", response.text)

            assert response.status_code == 404

            assert response.json()["detail"] == "Task not found"

            # The endpoint must stop before processing the outcome.
            mock_success_rate.assert_not_called()
            mock_create_outcome.assert_not_called()
            mock_update_task.assert_not_called()
            mock_learn.assert_not_called()

            print("Cross-user task access was rejected.")

            # 6. Verify that User A's data remains unchanged.
            with TestSessionLocal() as db:

                saved_task = db.query(Task).filter(
                    Task.id == task_id,
                    Task.user_id == owner_id,
                ).first()

                owner_outcome_count = db.query(
                    TaskOutcome
                ).filter(
                    TaskOutcome.user_id == owner_id,
                    TaskOutcome.task_id == task_id,
                ).count()

                other_user_outcome_count = db.query(
                    TaskOutcome
                ).filter(
                    TaskOutcome.user_id == other_user_id,
                    TaskOutcome.task_id == task_id,
                ).count()

                experience_count = db.query(
                    Experience
                ).filter(
                    Experience.task_id == task_id,
                ).count()

                assert saved_task is not None
                assert saved_task.status == "pending"
                assert owner_outcome_count == 0
                assert other_user_outcome_count == 0
                assert experience_count == 0

                print("\n===== DATABASE VERIFICATION =====")
                print("Task owner:", saved_task.user_id)
                print("Task status:", saved_task.status)
                print("Owner outcomes:", owner_outcome_count)
                print("Other user's outcomes:", other_user_outcome_count)
                print("RL experiences:", experience_count)

            print("\nUser isolation API test passed!")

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
    test_user_cannot_access_another_users_task()