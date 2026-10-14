from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.models.task import Task
from backend.models.experience import Experience

from backend.database import experience_repository
from backend.rl.rewards import calculate_action_rewards
from backend.rl.decision import make_decision
from backend.rl.state import get_state_key


def test_multiple_experiences_influence_decision():

    user_id = 3
    task_id = 9902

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

    # Create the required tables.
    Task.__table__.create(test_engine)
    Experience.__table__.create(test_engine)

    try:
        # Use the same state for all experiences.
        state = {
            "task_id": task_id,
            "task_title": "Multiple experience test",
            "priority": "medium",
            "status": "pending",
            "deadline": None,
            "available_time": "2 hours",
            "success_rate": 0.5,
            "difficulty": "medium",
        }

        # Create a task for the experiences.
        with TestSessionLocal() as db:
            task = Task(
                id=task_id,
                user_id=user_id,
                title="Multiple experience test",
                description="Testing reward-based learning",
                status="pending",
                priority="medium",
                difficulty="medium",
                available_time="2 hours",
                rl_action="schedule_task",
            )

            db.add(task)
            db.flush()

            # Record four experiences with different rewards.
            experiences = [
                Experience(
                    user_id=user_id,
                    task_id=task_id,
                    state=state,
                    action="schedule_task",
                    reward=1.0,
                ),
                Experience(
                    user_id=user_id,
                    task_id=task_id,
                    state=state,
                    action="schedule_task",
                    reward=1.0,
                ),
                Experience(
                    user_id=user_id,
                    task_id=task_id,
                    state=state,
                    action="split_task",
                    reward=-1.0,
                ),
                Experience(
                    user_id=user_id,
                    task_id=task_id,
                    state=state,
                    action="split_task",
                    reward=-1.0,
                ),
            ]

            db.add_all(experiences)
            db.commit()

        # Route the real repository to the isolated database.
        with patch(
            "backend.database.experience_repository.SessionLocal",
            TestSessionLocal,
        ):

            # 1. Retrieve experiences using the real repository.
            saved_experiences = (
                experience_repository.get_experiences(user_id)
            )

            assert len(saved_experiences) == 4

            print("\nExperiences retrieved:", len(saved_experiences))

            # 2. Calculate average rewards from actual saved records.
            rewards = calculate_action_rewards(user_id)

            state_key = get_state_key(state)

            assert rewards[state_key]["schedule_task"] == 1.0
            assert rewards[state_key]["split_task"] == -1.0

            print("Learned rewards:", rewards[state_key])

            # 3. Make a decision using real experience retrieval
            # and real reward calculation.
            # Disable exploration for a deterministic result.
            with patch(
                "backend.rl.decision.calculate_epsilon",
                return_value=0.0,
            ):
                decision = make_decision(
                    user_id=user_id,
                    state=state,
                )

            assert decision["experience_count"] == 4
            assert decision["action_rewards"]["schedule_task"] == 1.0
            assert decision["action_rewards"]["split_task"] == -1.0
            assert decision["action"] == "schedule_task"

            print("Selected action:", decision["action"])
            print("\nMultiple-experience learning test passed!")

    finally:
        test_engine.dispose()

if __name__ == "__main__":
    test_multiple_experiences_influence_decision()