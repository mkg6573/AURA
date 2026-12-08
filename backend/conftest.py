import importlib
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

def pytest_configure(config):
    # Some legacy diagnostic scripts query the database during test collection.
    directory = TemporaryDirectory()
    config.add_cleanup(directory.cleanup)
    env = pytest.MonkeyPatch()
    config.add_cleanup(env.undo)
    env.setenv("DATABASE_URL", f"sqlite:///{Path(directory.name) / 'collection.db'}")
    env.setenv("SECRET_KEY", "isolated-pytest-signing-key")
    env.setenv("GROQ_API_KEY", "")

    from backend.database.create_tables import create_tables, engine

    create_tables()
    config.add_cleanup(engine.dispose)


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
    # 2. Create tables for the registered models
    # -----------------------------------------

    from backend.database.connection import Base

    Base.metadata.create_all(bind=engine)

    # -----------------------------------------
    # 3. Redirect application sessions to SQLite
    # -----------------------------------------

    modules = [
        "backend.database.connection",
        "backend.main",
        "backend.api.workspace",
        "backend.api.calendar_routes",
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
    # 4. Create test database session
    # -----------------------------------------

    db = TestingSessionLocal()

    try:
        yield db

    finally:

        db.close()
        engine.dispose()