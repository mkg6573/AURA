from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import backend.main as main

from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience

from backend.database import experience_repository
from backend.rl.rewards import calculate_action_rewards
from backend.rl.decision import make_decision
from backend.rl.state import get_state_key


def test_api_outcome_influences_future_decision():
    user_id = 3
    task_id = 9901

    # Create an isolated SQLite database.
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

    # Create the required database tables.
    Task.__table__.create(test_engine)
    TaskOutcome.__table__.create(test_engine)
    Experience.__table__.create(test_engine)

    try:
        # Create a task before submitting its outcome.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="RL integration test",
                description="Verify learning from an API outcome",
                status="pending",
                priority="medium",
                difficulty="medium",
                available_time="2 hours",
                rl_action="schedule_task",
            )

            db.add(task)
            db.commit()

        # Authenticate as the test user.
        main.app.dependency_overrides[
            main.get_current_user
        ] = lambda: user_id

        # Route API and experience-repository database operations
        # to the same isolated SQLite database.
        with (
            patch(
                "backend.main.SessionLocal",
                TestSessionLocal,
            ),
            patch(
                "backend.database.experience_repository.SessionLocal",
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
            # 1. Submit a real API request.
            with TestClient(main.app) as client:
                response = client.post(
                    f"/tasks/{task_id}/outcome",
                    json={
                        "result": "completed",
                        "feedback": "Completed the task successfully",
                    },
                )

            assert response.status_code == 200, response.text

            response_data = response.json()

            assert response_data["task_id"] == task_id
            assert response_data["result"] == "completed"
            assert response_data["reward"] == 1.0
            assert response_data["rl_action"] == "schedule_task"
            assert response_data["experience_id"] is not None

            print("\n1. API outcome saved successfully.")

            # 2. Verify the experience was persisted.
            with TestSessionLocal() as db:
                saved_experience = (
                    db.query(Experience)
                    .filter(
                        Experience.user_id == user_id,
                        Experience.task_id == task_id,
                    )
                    .one()
                )

                assert saved_experience.action == "schedule_task"
                assert saved_experience.reward == 1.0

                state = saved_experience.state

                assert isinstance(state, dict)
                assert state["task_id"] == task_id

            print("2. RL experience persisted successfully.")

            # 3. Retrieve experiences through the real repository.
            experiences = experience_repository.get_experiences(
                user_id
            )

            assert len(experiences) == 1
            assert experiences[0].task_id == task_id

            print(
                "3. Retrieved experiences:",
                len(experiences),
            )

            # 4. Calculate rewards using the real reward calculator.
            rewards = calculate_action_rewards(user_id)

            state_key = get_state_key(state)

            assert state_key in rewards
            assert rewards[state_key]["schedule_task"] == 1.0

            print("4. Calculated rewards:", rewards[state_key])

            # 5. Make a decision using the actual decision pipeline.
            # Disable exploration so the test is deterministic.
            with patch(
                "backend.rl.decision.calculate_epsilon",
                return_value=0.0,
            ):
                decision = make_decision(
                    user_id=user_id,
                    state=state,
                )

            assert decision["experience_count"] == 1
            assert decision["state_key"] == state_key
            assert decision["action_rewards"]["schedule_task"] == 1.0
            assert decision["action"] == "schedule_task"

            print("5. Future action:", decision["action"])
            print("\nAPI-to-RL learning integration test passed!")

    finally:
        main.app.dependency_overrides.pop(
            main.get_current_user,
            None,
        )
        test_engine.dispose()