import importlib

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database.connection import Base


@pytest.fixture
def test_db(monkeypatch, tmp_path):

    # -----------------------------------------
    # 1. Create an isolated SQLite database
    # -----------------------------------------

    database_file = tmp_path / "aura_test.db"

    engine = create_engine(
        f"sqlite:///{database_file}",
        connect_args={"check_same_thread": False},
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    # -----------------------------------------
    # 2. Import all required models
    # -----------------------------------------

    from backend.models.task import Task
    from backend.models.task_outcome import TaskOutcome
    from backend.models.experience import Experience
    from backend.models.reflection import ReflectionRecord

    # -----------------------------------------
    # 3. Create database tables
    # -----------------------------------------

    Base.metadata.create_all(bind=engine)

    # -----------------------------------------
    # 4. Redirect application sessions to SQLite
    # -----------------------------------------

    modules = [
        "backend.database.connection",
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
        "backend.agents.reflection",
    ]

    for module_name in modules:

        module = importlib.import_module(module_name)

        if hasattr(module, "SessionLocal"):

            monkeypatch.setattr(
                module,
                "SessionLocal",
                TestingSessionLocal,
            )

    # -----------------------------------------
    # 5. Create test database session
    # -----------------------------------------

    db = TestingSessionLocal()

    try:
        yield db

    finally:

        db.close()
        engine.dispose()