import importlib

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from backend.database.connection import Base


@pytest.fixture
def test_db(monkeypatch):

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    # Import all required models.
    from backend.models.task import Task
    from backend.models.task_outcome import TaskOutcome
    from backend.models.experience import Experience
    from backend.models.reflection import ReflectionRecord

    Base.metadata.create_all(bind=engine)

    # Redirect database sessions to SQLite.
    modules = [
        "backend.main",
        "backend.graph.workflow",
        "backend.database.task_repository",
        "backend.database.experience_repository",
        "backend.database.outcome_repository",
        "backend.database.reflection_repository",
        "backend.database.user_repository",
        "backend.rl.agent",
        "backend.rl.scheduling_conflicts",
        "backend.agents.reflection_service",
        "backend.agents.reflection"
    ]

    for module_name in modules:
        module = importlib.import_module(module_name)

        if hasattr(module, "SessionLocal"):
            monkeypatch.setattr(
                module,
                "SessionLocal",
                TestingSessionLocal,
            )

    db = TestingSessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()