import re

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo


IST = ZoneInfo("Asia/Kolkata")

STUDY_START_HOUR = 18
STUDY_END_HOUR = 22

MAX_DAILY_MINUTES = 240
DEFAULT_DAILY_MINUTES = 120


def normalize_ist(value: datetime) -> datetime:

    if value.tzinfo is None:
        return value.replace(tzinfo=IST)

    return value.astimezone(IST)


def parse_available_minutes(
    available_time: str | None
) -> int:

    if not available_time:
        return DEFAULT_DAILY_MINUTES

    text = str(available_time).lower().strip()

    hours = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:hours?|hrs?|h)\b",
        text
    )

    minutes = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:minutes?|mins?|m)\b",
        text
    )

    total = 0

    if hours:
        total += float(hours.group(1)) * 60

    if minutes:
        total += float(minutes.group(1))

    if not hours and not minutes:
        return DEFAULT_DAILY_MINUTES

    if total <= 0:
        raise ValueError(
            "Available time must be positive"
        )

    return min(
        MAX_DAILY_MINUTES,
        max(1, int(total))
    )


def move_to_study_window(
    candidate: datetime,
    duration_minutes: int,
    daily_minutes: int = MAX_DAILY_MINUTES
) -> datetime:

    if not 1 <= daily_minutes <= MAX_DAILY_MINUTES:
        raise ValueError("Invalid daily availability")

    if duration_minutes <= 0:
        raise ValueError(
            "Task duration must be positive"
        )

    if duration_minutes > daily_minutes:
        raise ValueError(
            "Task duration exceeds daily availability"
        )

    candidate = normalize_ist(candidate)

    study_start = candidate.replace(
        hour=STUDY_START_HOUR,
        minute=0,
        second=0,
        microsecond=0
    )

    study_end = study_start + timedelta(
        minutes=daily_minutes
    )

    candidate = max(candidate, study_start)

    if (
        candidate + timedelta(
            minutes=duration_minutes
        ) > study_end
    ):
        candidate = study_start + timedelta(days=1)

    return candidate


def choose_schedule_time(
    duration_minutes: int = 60,
    preferred_hour: int = STUDY_START_HOUR,
    last_scheduled_at: datetime | None = None,
    daily_minutes: int = MAX_DAILY_MINUTES
) -> datetime:

    now = datetime.now(IST)

    scheduled_at = now.replace(
        hour=preferred_hour,
        minute=0,
        second=0,
        microsecond=0
    )

    if scheduled_at <= now:
        scheduled_at += timedelta(days=1)

    if last_scheduled_at is not None:

        last_scheduled_at = normalize_ist(
            last_scheduled_at
        )

        scheduled_at = max(
            scheduled_at,
            last_scheduled_at
        )

    return move_to_study_window(
        candidate=scheduled_at,
        duration_minutes=duration_minutes,
        daily_minutes=daily_minutes
    )