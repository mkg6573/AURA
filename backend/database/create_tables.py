from backend.database.connection import Base, engine
from backend.models.experience import Experience
from backend.models.goal import Goal
from backend.models.google_calendar_connection import GoogleCalendarConnection
from backend.models.reflection import ReflectionRecord
from backend.models.task import Task
from backend.models.task_outcome import TaskOutcome
from backend.models.user import User


def create_tables():
    if engine is None:
        raise RuntimeError("Set DATABASE_URL before creating tables.")
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully.")
