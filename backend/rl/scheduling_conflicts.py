from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from backend.database.connection import SessionLocal
from backend.models.task import Task


IST = ZoneInfo("Asia/Kolkata")

STUDY_START_HOUR = 18
STUDY_END_HOUR = 22


def move_to_valid_window(
    candidate: datetime,
    duration_minutes: int
) -> datetime:
    """
    Ensure a task fits completely within the 6 PM–10 PM
    study window.
    """

    study_duration = (
        STUDY_END_HOUR - STUDY_START_HOUR
    ) * 60

    if duration_minutes <= 0:
        raise ValueError(
            "duration_minutes must be positive"
        )

    if duration_minutes > study_duration:
        raise ValueError(
            "Task duration cannot exceed the 4-hour study window"
        )

    candidate = candidate.astimezone(IST)

    study_start = candidate.replace(
        hour=STUDY_START_HOUR,
        minute=0,
        second=0,
        microsecond=0
    )

    study_end = candidate.replace(
        hour=STUDY_END_HOUR,
        minute=0,
        second=0,
        microsecond=0
    )

    # Before the study window: start at 6 PM.
    if candidate < study_start:
        candidate = study_start

    # After 10 PM, or insufficient time before 10 PM:
    # move to 6 PM the following day.
    if (
        candidate >= study_end
        or candidate + timedelta(
            minutes=duration_minutes
        ) > study_end
    ):
        candidate = (
            candidate + timedelta(days=1)
        ).replace(
            hour=STUDY_START_HOUR,
            minute=0,
            second=0,
            microsecond=0
        )

    return candidate


def find_available_slot(
    user_id: int,
    proposed_start: datetime,
    duration_minutes: int = 60,
    exclude_task_id: int | None = None,
    db=None
) -> datetime:
    """
    Find the next available task slot.

    Rules:
    1. Tasks must fit within 6 PM–10 PM.
    2. Tasks must not overlap other pending tasks.
    3. Rescheduling can exclude the task being moved.
    4. Supports shared database sessions.
    """

    if duration_minutes <= 0:
        raise ValueError(
            "duration_minutes must be positive"
        )

    if proposed_start.tzinfo is None:
        proposed_start = proposed_start.replace(
            tzinfo=IST
        )
    else:
        proposed_start = proposed_start.astimezone(
            IST
        )

    # Ensure the initial candidate fits the study window.
    candidate = move_to_valid_window(
        proposed_start,
        duration_minutes
    )

    # Create a session only if one was not provided.
    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:
        query = db.query(Task).filter(
            Task.user_id == user_id,
            Task.status == "pending",
            Task.scheduled_at.isnot(None)
        )

        # Ignore the task being rescheduled.
        if exclude_task_id is not None:
            query = query.filter(
                Task.id != exclude_task_id
            )

        existing_tasks = query.all()

        while True:

            candidate = move_to_valid_window(
                candidate,
                duration_minutes
            )

            candidate_end = candidate + timedelta(
                minutes=duration_minutes
            )

            conflict_end = None

            for existing_task in existing_tasks:

                existing_start = existing_task.scheduled_at

                if existing_start.tzinfo is None:
                    existing_start = existing_start.replace(
                        tzinfo=IST
                    )
                else:
                    existing_start = existing_start.astimezone(
                        IST
                    )

                existing_duration = (
                    existing_task.duration_minutes or 60
                )

                existing_end = (
                    existing_start
                    + timedelta(
                        minutes=existing_duration
                    )
                )

                # Check whether the time intervals overlap.
                if (
                    candidate < existing_end
                    and candidate_end > existing_start
                ):

                    if (
                        conflict_end is None
                        or existing_end > conflict_end
                    ):
                        conflict_end = existing_end

            # No conflict: return the available slot.
            if conflict_end is None:
                return candidate

            # Try again after the conflicting task ends.
            candidate = conflict_end

    finally:
        # Close only sessions created inside this function.
        if close_db:
            db.close()