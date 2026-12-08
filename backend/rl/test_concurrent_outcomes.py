import threading
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor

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


class TestOutcome(Base):
    __tablename__ = "test_concurrent_outcomes"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    task_id = Column(Integer, nullable=False)
    result = Column(String, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "task_id",
            name="uq_test_concurrent_user_task",
        ),
    )


def test_concurrent_outcomes(tmp_path):
    # Create an isolated SQLite database.
    engine = create_engine(
        f"sqlite:///{tmp_path / 'concurrent_outcomes_test.db'}",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)

    Session = sessionmaker(bind=engine)

    # Make both threads attempt insertion at nearly the same time.
    barrier = threading.Barrier(2)

    def insert_outcome():
        db = Session()

        try:
            barrier.wait()

            outcome = TestOutcome(
                user_id=3,
                task_id=100,
                result="completed",
            )

            db.add(outcome)
            db.commit()

            return "success"

        except IntegrityError:
            db.rollback()
            return "duplicate_rejected"

        finally:
            db.close()

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(
                executor.map(
                    lambda _: insert_outcome(),
                    range(2),
                )
            )

        print("Concurrent request results:", results)

        assert results.count("success") == 1
        assert results.count("duplicate_rejected") == 1

        db = Session()

        try:
            count = db.query(TestOutcome).filter(
                TestOutcome.user_id == 3,
                TestOutcome.task_id == 100,
            ).count()

            print("Saved outcomes:", count)

            assert count == 1

        finally:
            db.close()

        print("\nConcurrent outcome test passed!")

    finally:
        Base.metadata.drop_all(engine)
        engine.dispose()


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        test_concurrent_outcomes(Path(directory))