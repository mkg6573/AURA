from sqlalchemy import Column, Integer, String, Text, DateTime, Float,UniqueConstraint
from sqlalchemy.sql import func

from backend.database.connection import Base


class TaskOutcome(Base):
    __tablename__ = "task_outcomes"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "task_id",
            name="uq_task_outcomes_user_task",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        nullable=False,
        index=True
    )

    task_id = Column(
        Integer,
        nullable=False,
        index=True
    )

    actual_minutes = Column(Integer)
    session_feedback = Column(String(20))
    updated_at = Column(DateTime(timezone=True))

    result = Column(
        String(50),
        nullable=False
    )

    feedback = Column(
        Text,
        nullable=True
    )

    reward = Column(
        Float,
        nullable=True
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )