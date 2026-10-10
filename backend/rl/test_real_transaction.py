from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.connection import Base
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience


def test_transaction_commit():
    """Verify that all three records are committed together."""

    # Create an isolated, temporary SQLite database.
    engine = create_engine("sqlite:///:memory:")
    TestSession = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine
    )

    Base.metadata.create_all(
        engine,
        tables=[
            Task.__table__,
            TaskOutcome.__table__,
            Experience.__table__,
        ]
    )

    db = TestSession()

    try:
        # 1. Create a task.
        task = Task(
            user_id=3,
            title="Transaction Test Task",
            description="Temporary test task",
            status="pending",
            rl_action="schedule_task",
        )
        db.add(task)
        db.flush()

        task_id = task.id

        # 2. Record the task outcome.
        outcome = TaskOutcome(
            user_id=3,
            task_id=task_id,
            result="completed",
            feedback="Transaction test succeeded",
            reward=1.0,
            completed_at=datetime.now(timezone.utc),
        )
        db.add(outcome)

        # 3. Update the task status.
        task.status = "completed"
        task.completed_at = datetime.now(timezone.utc)

        # 4. Record the RL experience.
        experience = Experience(
            user_id=3,
            task_id=task_id,
            state={"difficulty": "medium"},
            action="schedule_task",
            reward=1.0,
        )
        db.add(experience)

        # Commit all three changes together.
        db.commit()

        # Verify the committed records.
        saved_task = db.query(Task).filter_by(id=task_id).first()
        saved_outcome = (
            db.query(TaskOutcome)
            .filter_by(task_id=task_id)
            .first()
        )
        saved_experience = (
            db.query(Experience)
            .filter_by(task_id=task_id)
            .first()
        )

        assert saved_task.status == "completed"
        assert saved_outcome.result == "completed"
        assert saved_experience.action == "schedule_task"
        assert saved_experience.reward == 1.0

        print("Transaction commit test passed!")
        print("Task status:", saved_task.status)
        print("Outcome:", saved_outcome.result)
        print("RL action:", saved_experience.action)
        print("All three records were committed successfully.")

    finally:
        db.close()
        Base.metadata.drop_all(
            engine,
            tables=[
                Experience.__table__,
                TaskOutcome.__table__,
                Task.__table__,
            ]
        )
        engine.dispose()


def test_transaction_rollback():
    """Verify that uncommitted changes are rolled back."""

    engine = create_engine("sqlite:///:memory:")
    TestSession = sessionmaker(bind=engine)

    Base.metadata.create_all(
        engine,
        tables=[
            Task.__table__,
            TaskOutcome.__table__,
            Experience.__table__,
        ]
    )

    db = TestSession()

    try:
        task = Task(
            user_id=3,
            title="Rollback Test Task",
            status="pending",
        )
        db.add(task)
        db.commit()

        task_id = task.id

        try:
            # Begin a new transaction.
            task.status = "completed"

            outcome = TaskOutcome(
                user_id=3,
                task_id=task_id,
                result="completed",
                reward=1.0,
            )
            db.add(outcome)

            experience = Experience(
                user_id=3,
                task_id=task_id,
                state={"difficulty": "medium"},
                action="schedule_task",
                reward=1.0,
            )
            db.add(experience)

            db.flush()

            # Simulate a failure before committing.
            raise RuntimeError("Simulated learning failure")

        except RuntimeError:
            db.rollback()

        # Verify that the transaction's changes were undone.
        saved_task = db.query(Task).filter_by(id=task_id).first()
        saved_outcome = (
            db.query(TaskOutcome)
            .filter_by(task_id=task_id)
            .first()
        )
        saved_experience = (
            db.query(Experience)
            .filter_by(task_id=task_id)
            .first()
        )

        assert saved_task.status == "pending"
        assert saved_outcome is None
        assert saved_experience is None

        print("\nTransaction rollback test passed!")
        print("Task status restored:", saved_task.status)
        print("Outcome insertion rolled back.")
        print("Experience insertion rolled back.")

    finally:
        db.close()
        Base.metadata.drop_all(
            engine,
            tables=[
                Experience.__table__,
                TaskOutcome.__table__,
                Task.__table__,
            ]
        )
        engine.dispose()


if __name__ == "__main__":
    test_transaction_commit()
    test_transaction_rollback()