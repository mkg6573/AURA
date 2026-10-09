from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


IST = ZoneInfo("Asia/Kolkata")

STUDY_START_HOUR = 18
STUDY_END_HOUR = 22


def choose_schedule_time(
    duration_minutes: int = 60,
    preferred_hour: int = STUDY_START_HOUR,
    last_scheduled_at: datetime | None = None
) -> datetime:

    now = datetime.now(IST)

    if duration_minutes <= 0:
        raise ValueError("duration_minutes must be positive")

    if duration_minutes > (
        (STUDY_END_HOUR - STUDY_START_HOUR) * 60
    ):
        raise ValueError(
            "Task duration cannot exceed 240 minutes"
        )

    # Start at the preferred time today.
    scheduled_at = now.replace(
        hour=preferred_hour,
        minute=0,
        second=0,
        microsecond=0
    )

    # If today's preferred time has passed, use tomorrow.
    if scheduled_at <= now:
        scheduled_at += timedelta(days=1)

    # Ensure the task fits within the study window.
    study_end = scheduled_at.replace(
        hour=STUDY_END_HOUR,
        minute=0,
        second=0,
        microsecond=0
    )

    if (
        scheduled_at + timedelta(minutes=duration_minutes)
        > study_end
    ):
        scheduled_at = (
            scheduled_at + timedelta(days=1)
        ).replace(
            hour=STUDY_START_HOUR,
            minute=0,
            second=0,
            microsecond=0
        )

    # Schedule after the previous task when provided.
    if last_scheduled_at is not None:

        # Normalize the previous task's end time to IST.
        if last_scheduled_at.tzinfo is None:
            last_scheduled_at = last_scheduled_at.replace(
                tzinfo=IST
            )
        else:
            last_scheduled_at = last_scheduled_at.astimezone(IST)

        # The workflow passes the PREVIOUS TASK'S END TIME.
        # Do not add the current task's duration here.
        if last_scheduled_at > scheduled_at:
            scheduled_at = last_scheduled_at

        # Ensure the next task fits within the study window.
        study_end = scheduled_at.replace(
            hour=STUDY_END_HOUR,
            minute=0,
            second=0,
            microsecond=0
        )

        if (
            scheduled_at.hour >= STUDY_END_HOUR
            or scheduled_at + timedelta(minutes=duration_minutes)
            > study_end
        ):
            scheduled_at = (
                scheduled_at + timedelta(days=1)
            ).replace(
                hour=STUDY_START_HOUR,
                minute=0,
                second=0,
                microsecond=0
            )

    return scheduled_at