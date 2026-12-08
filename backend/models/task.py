from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from backend.database.connection import Base

class Task(Base):
    __tablename__ = "tasks"

    goal_id = Column(Integer, ForeignKey("goals.id"), index=True)
    plan_order = Column(Integer)
    calendar_event_id = Column(String(32))

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    parent_task_id = Column(
        Integer,
        nullable=True
    )
    
    user_id = Column(
        Integer,
        nullable=False,
        index=True
    )
    
    title = Column(
        String(255),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    status = Column(
        String(50),
        default="pending"
    )

    rl_action = Column(
        String(100),
        nullable=True
    )

    rl_state = Column(
        JSON,
        nullable=True
    )

    priority = Column(
        String(50),
        default="medium"
    )

    difficulty = Column(
        String(20), 
        default="medium"
    )

    available_time = Column(
        String(100),
        nullable=True
    )

    duration_minutes = Column(
        Integer, 
        nullable=True
    )

    deadline = Column(
        String(100),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    scheduled_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at = Column(
        DateTime(timezone=True),
        nullable=True
    )
    