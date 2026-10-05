from backend.database.connection import engine, Base
from backend.models.task import Task
from backend.models.user import User


print("Creating database tables...")

Base.metadata.create_all(bind=engine)

print("Database tables created successfully! ✅")