from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_successful_outcome_through_api():

    user_id = 3
    task_id = 369

    print("\n===== SUCCESSFUL OUTCOME API TEST =====")

    # 1. Create an isolated in-memory SQLite database.
    # This test will not modify the production Neon database.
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

        # 3. Insert a task with an existing RL action.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="Successful outcome integration test",
                description="Testing AURA's learning workflow",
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
            # 5. Redirect the endpoint to the test database.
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
            ):

                # Send a real HTTP request through FastAPI.
                with TestClient(main.app) as client:
                    response = client.post(
                        f"/tasks/{task_id}/outcome",
                        json={
                            "result": "completed",
                            "feedback": "Completed successfully",
                        },
                    )

            # 6. Verify the API response.
            print("HTTP status:", response.status_code)
            print("Response:", response.json())

            assert response.status_code == 200, (
                f"Expected HTTP 200, received {response.status_code}: "
                f"{response.text}"
            )

            body = response.json()

            assert body["task_id"] == task_id
            assert body["result"] == "completed"
            assert body["reward"] == 1.0
            assert body["rl_action"] == "schedule_task"
            assert body["experience_id"] is not None

            # 7. Verify the task, outcome, and experience in SQLite.
            with TestSessionLocal() as db:

                saved_task = db.query(Task).filter(
                    Task.id == task_id,
                    Task.user_id == user_id,
                ).first()

                saved_outcomes = db.query(TaskOutcome).filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == task_id,
                ).all()

                saved_experiences = db.query(Experience).filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                ).all()

                # The task must now be completed.
                assert saved_task is not None
                assert saved_task.status == "completed"

                # Exactly one outcome must be stored.
                assert len(saved_outcomes) == 1
                assert saved_outcomes[0].result == "completed"
                assert saved_outcomes[0].reward == 1.0

                # Exactly one RL experience must be stored.
                assert len(saved_experiences) == 1
                assert saved_experiences[0].action == "schedule_task"
                assert saved_experiences[0].reward == 1.0
                assert saved_experiences[0].user_id == user_id
                assert saved_experiences[0].task_id == task_id

                # Verify the experience contains the recorded state.
                assert isinstance(saved_experiences[0].state, dict)
                assert saved_experiences[0].state["task_id"] == task_id

                print("\n===== DATABASE VERIFICATION =====")
                print("Task status:", saved_task.status)
                print("Saved outcomes:", len(saved_outcomes))
                print("Saved experiences:", len(saved_experiences))
                print("Outcome result:", saved_outcomes[0].result)
                print("Outcome reward:", saved_outcomes[0].reward)
                print("RL action:", saved_experiences[0].action)
                print("RL reward:", saved_experiences[0].reward)

            print("\nSuccessful outcome API integration test passed!")

        finally:
            # Restore authentication configuration.
            main.app.dependency_overrides.pop(
                main.get_current_user,
                None,
            )

    finally:
        # Close the isolated test database.
        test_engine.dispose()


if __name__ == "__main__":
    test_successful_outcome_through_api()