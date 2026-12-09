
from backend.database.connection import engine, Base
from backend.models.goal import Goal
from backend.models.task import Task
from backend.models.user import User
from backend.models.task_outcome import TaskOutcome
from backend.models.experience import Experience
from backend.models.reflection import ReflectionRecord
from backend.models.google_calendar_connection import (
    GoogleCalendarConnection
)

print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully! ✅")