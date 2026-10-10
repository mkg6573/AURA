from unittest.mock import patch

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database.connection import Base
from backend.database.experience_repository import create_experience
from backend.models.experience import Experience
from backend.rl.policy import choose_action
from backend.rl.rewards import calculate_action_rewards
from backend.rl.state import get_state_key


def test_learning_integration():

    # 1. Create an isolated SQLite database.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    Base.metadata.create_all(
        engine,
        tables=[Experience.__table__],
    )

    db = TestSession()

    try:
        user_id = 999
        task_id = 999

        state = {
            "difficulty": "medium",
            "priority": "medium",
            "available_time": "2 hours",
            "success_rate": 0.5,
        }

        # 2. Save the initial learning experiences.
        create_experience(
            user_id=user_id,
            task_id=task_id,
            state=state,
            action="schedule_task",
            reward=0.2,
            db=db,
        )

        create_experience(
            user_id=user_id,
            task_id=task_id,
            state=state,
            action="split_task",
            reward=0.8,
            db=db,
        )

        db.commit()

        # 3. Calculate rewards from saved experiences.
        with patch(
            "backend.database.experience_repository.SessionLocal",
            TestSession,
        ):
            rewards_before = calculate_action_rewards(user_id)

        state_key = get_state_key(state)
        state_rewards_before = rewards_before[state_key]

        action_before = choose_action(
            state=state,
            action_rewards=state_rewards_before,
            epsilon=0.0,
        )

        print("===== BEFORE NEW EXPERIENCES =====")
        print("State key:", state_key)
        print("Learned rewards:", state_rewards_before)
        print("Selected action:", action_before)

        assert action_before == "split_task"

        # 4. Record new positive experiences for schedule_task.
        for _ in range(4):
            create_experience(
                user_id=user_id,
                task_id=task_id,
                state=state,
                action="schedule_task",
                reward=1.0,
                db=db,
            )

        db.commit()

        # 5. Recalculate rewards using all saved experiences.
        with patch(
            "backend.database.experience_repository.SessionLocal",
            TestSession,
        ):
            rewards_after = calculate_action_rewards(user_id)

        state_rewards_after = rewards_after[state_key]

        action_after = choose_action(
            state=state,
            action_rewards=state_rewards_after,
            epsilon=0.0,
        )

        print("\n===== AFTER NEW EXPERIENCES =====")
        print("Learned rewards:", state_rewards_after)
        print("Selected action:", action_after)

        assert action_after == "schedule_task"
        assert action_before != action_after

        print("\nLearning integration test passed!")

    finally:
        db.close()
        Base.metadata.drop_all(
            engine,
            tables=[Experience.__table__],
        )
        engine.dispose()


if __name__ == "__main__":
    test_learning_integration()