from sqlalchemy import Column, Integer, Text, DateTime
from sqlalchemy.sql import func

from backend.database.connection import Base


class ReflectionRecord(Base):
    __tablename__ = "reflections"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, nullable=False, index=True)

    summary = Column(Text, nullable=False)

    strengths = Column(Text, nullable=True)

    weaknesses = Column(Text, nullable=True)

    recommendation = Column(Text, nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )