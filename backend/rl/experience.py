from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    JSON,
    ForeignKey,
    UniqueConstraint,
)
from sqlalchemy.sql import func

from backend.database.connection import Base


class Experience(Base):
    __tablename__ = "experiences"

    __table_args__ = (
        UniqueConstraint(
            "outcome_id",
            name="uq_experiences_outcome_id",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        nullable=False,
        index=True,
    )

    task_id = Column(
        Integer,
        nullable=False,
        index=True,
    )

    # The outcome that generated this learning experience.
    # Nullable to preserve existing historical records.
    outcome_id = Column(
        Integer,
        ForeignKey("task_outcomes.id"),
        nullable=True,
        index=True,
    )

    # Information about the situation when the decision was made.
    state = Column(
        JSON,
        nullable=False,
    )

    # Decision/action taken by AURA.
    action = Column(
        String(100),
        nullable=False,
    )

    # Result received after the action.
    reward = Column(
        Float,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )