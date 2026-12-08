from sqlalchemy import Column, Date, DateTime, ForeignKey, Integer, String, Text, Time, UniqueConstraint, Uuid
from sqlalchemy.sql import func

from backend.database.connection import Base


class Goal(Base):
    __tablename__ = "goals"
    __table_args__ = (UniqueConstraint("user_id", "request_id", name="uq_goals_user_request"),)

    request_id = Column(Uuid)

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title = Column(String(140), nullable=False)
    details = Column(Text, nullable=False)
    deadline = Column(Date, nullable=False)
    time_zone = Column(String(64), nullable=False)
    preferred_time = Column(Time, nullable=False)
    session_minutes = Column(Integer, nullable=False)
    domain = Column(String(40), nullable=False)
    difficulty = Column(String(20), nullable=False)
    plan_note = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
