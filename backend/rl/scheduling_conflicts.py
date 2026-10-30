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


