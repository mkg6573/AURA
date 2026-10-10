from sqlalchemy import (
    Column,
    Integer,
    String,
    UniqueConstraint,
    create_engine,
)
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()


class TestTaskOutcome(Base):
    __tablename__ = "test_task_outcomes"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    task_id = Column(Integer, nullable=False)
    result = Column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "task_id",
            name="uq_test_outcomes_user_task",
        ),
    )


def test_unique_outcome_constraint():
    # Create an isolated in-memory SQLite database.
    engine = create_engine("sqlite:///:memory:")

    Base.metadata.create_all(engine)

    TestSession = sessionmaker(bind=engine)
    db = TestSession()

    try:
        # Insert the first outcome.
        first_outcome = TestTaskOutcome(
            user_id=3,
            task_id=23,
            result="completed",
        )

        db.add(first_outcome)
        db.commit()

        print("First outcome inserted successfully.")

        # Attempt to insert a duplicate outcome.
        duplicate_outcome = TestTaskOutcome(
            user_id=3,
            task_id=23,
            result="completed",
        )

        db.add(duplicate_outcome)

        try:
            db.commit()
            raise AssertionError(
                "Duplicate outcome was unexpectedly accepted."
            )

        except IntegrityError:
            db.rollback()
            print("Duplicate outcome rejected by the database.")

        # Verify that another user can have an outcome for that task.
        another_user_outcome = TestTaskOutcome(
            user_id=4,
            task_id=23,
            result="completed",
        )

        db.add(another_user_outcome)
        db.commit()

        print("Different user outcome accepted successfully.")

        # Verify the final number of records.
        count = db.query(TestTaskOutcome).count()

        assert count == 2

        print("Total stored outcomes:", count)
        print("\nUnique constraint test passed!")

    finally:
        db.close()
        engine.dispose()


if __name__ == "__main__":
    test_unique_outcome_constraint()