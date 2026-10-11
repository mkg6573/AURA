import os
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_concurrent_outcome_requests():

    user_id = 3
    task_id = 372
    request_count = 2

    print("\n===== CONCURRENT OUTCOME API TEST =====")

    # 1. Create a temporary SQLite database file.
    # Both requests use this database, but sessions can use
    # separate connections. Production Neon is not used.
    fd, database_path = tempfile.mkstemp(
        suffix=".db",
        prefix="aura_concurrent_test_",
    )
    os.close(fd)

    test_engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={
            "check_same_thread": False,
            "timeout": 10,
        },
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

        # 3. Insert one task with an RL action.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="Concurrent outcome test",
                description="Test simultaneous submissions",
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

        # Synchronize requests before sending them.
        barrier = threading.Barrier(request_count)

        def send_request():
            # Each worker creates its own HTTP client.
            with TestClient(main.app) as client:
                barrier.wait(timeout=10)

                return client.post(
                    f"/tasks/{task_id}/outcome",
                    json={
                        "result": "completed",
                        "feedback": "Concurrent API test",
                    },
                )

        try:
            # 5. Redirect endpoint database access to SQLite.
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

                # Submit both requests concurrently.
                with ThreadPoolExecutor(
                    max_workers=request_count
                ) as pool:

                    futures = [
                        pool.submit(send_request)
                        for _ in range(request_count)
                    ]

                    responses = [
                        future.result(timeout=30)
                        for future in futures
                    ]

            # 6. Display the HTTP responses.
            statuses = sorted(
                response.status_code
                for response in responses
            )

            print("HTTP statuses:", statuses)

            for response in responses:
                print(
                    "Response:",
                    response.status_code,
                    response.text,
                )

            # Exactly one request should succeed.
            # The duplicate should return HTTP 409.
            assert statuses == [200, 409], (
                f"Expected one HTTP 200 and one HTTP 409; "
                f"received {statuses}"
            )

            # 7. Verify the final database state.
            with TestSessionLocal() as db:

                saved_task = db.query(Task).filter(
                    Task.id == task_id,
                    Task.user_id == user_id,
                ).first()

                outcomes = db.query(TaskOutcome).filter(
                    TaskOutcome.user_id == user_id,
                    TaskOutcome.task_id == task_id,
                ).all()

                experiences = db.query(Experience).filter(
                    Experience.user_id == user_id,
                    Experience.task_id == task_id,
                ).all()

                assert saved_task is not None
                assert saved_task.status == "completed"
                assert len(outcomes) == 1
                assert len(experiences) == 1

                print("\n===== DATABASE VERIFICATION =====")
                print("Task status:", saved_task.status)
                print("Saved outcomes:", len(outcomes))
                print("Saved experiences:", len(experiences))

            print("\nConcurrent outcome API test passed!")

        finally:
            # Restore authentication configuration.
            main.app.dependency_overrides.pop(
                main.get_current_user,
                None,
            )

    finally:
        # Close the engine and remove the temporary database.
        test_engine.dispose()

        try:
            os.remove(database_path)
        except OSError:
            print(
                "Warning: Could not remove temporary database:",
                database_path,
            )


if __name__ == "__main__":
    test_concurrent_outcome_requests()