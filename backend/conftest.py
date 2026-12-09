import importlib

import pytest

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from backend.database.connection import Base
from backend.database.connection import engine as production_engine


# ==========================================
# 1. Protect the production database
# ==========================================

@pytest.fixture(scope="session", autouse=True)
def protect_production_database():

    def block_database_access(
        conn,
        cursor,
        statement,
        parameters,
        context,
        executemany
    ):
        raise RuntimeError(
            "Production database access is blocked during tests. "
            "Use the isolated test_db fixture or mock database calls."
        )

    def block_connection(
        dialect,
        conn_rec,
        cargs,
        cparams
    ):
        raise RuntimeError(
            "Production database connections are blocked "
            "during tests."
        )

    event.listen(
        production_engine,
        "before_cursor_execute",
        block_database_access
    )

    event.listen(
        production_engine,
        "do_connect",
        block_connection
    )

    try:
        yield

    finally:

        event.remove(
            production_engine,
            "before_cursor_execute",
            block_database_access
        )

        event.remove(
            production_engine,
            "do_connect",
            block_connection
        )


# ==========================================
# 2. Isolated test database
# ==========================================

@pytest.fixture
def test_db(monkeypatch, tmp_path):

    database_file = tmp_path / "aura_test.db"

    engine = create_engine(
        f"sqlite:///{database_file}",
        connect_args={
            "check_same_thread": False
        },
    )

    TestingSessionLocal = sessionmaker(
        autocommit=False,
        autoflush=False,
        bind=engine,
    )

    # ==========================================
    # 3. Import all required models
    # ==========================================

    from backend.models.user import User
    from backend.models.goal import Goal
    from backend.models.task import Task
    from backend.models.task_outcome import TaskOutcome
    from backend.models.experience import Experience
    from backend.models.reflection import ReflectionRecord

    from backend.models.google_calendar_connection import (
        GoogleCalendarConnection
    )

    # ==========================================
    # 4. Create isolated database tables
    # ==========================================

    Base.metadata.create_all(bind=engine)

    # ==========================================
    # 5. Redirect application database sessions
    # ==========================================

    modules = [
        "backend.database.connection",
        "backend.main",
        "backend.graph.workflow",

        # Database repositories
        "backend.database.user_repository",
        "backend.database.goal_repository",
        "backend.database.task_repository",
        "backend.database.experience_repository",
        "backend.database.outcome_repository",
        "backend.database.reflection_repository",

        # Reinforcement learning
        "backend.rl.agent",
        "backend.rl.learning",
        "backend.rl.user_stats",
        "backend.rl.action_executor",
        "backend.rl.scheduling_conflicts",

        # AI agents
        "backend.agents.reflection_service",
        "backend.agents.reflection",

        # Authentication and integrations
        "backend.auth.security",
        "backend.api.calendar_routes",
        "backend.integrations.google_calendar",
    ]

    for module_name in modules:

        module = importlib.import_module(
            module_name
        )

        if hasattr(module, "SessionLocal"):

            monkeypatch.setattr(
                module,
                "SessionLocal",
                TestingSessionLocal,
            )

    # ==========================================
    # 6. Create test database session
    # ==========================================

    db = TestingSessionLocal()

    try:

        yield db

    finally:

        db.rollback()
        db.close()
        engine.dispose()