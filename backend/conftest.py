import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.connection import Base


@pytest.fixture(scope="function")
def test_db():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    # Import models so SQLAlchemy registers their tables.
    from backend.models.task import Task
    from backend.models.task_outcome import TaskOutcome
    from backend.models.experience import Experience

    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()