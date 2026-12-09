from datetime import datetime, timedelta

from backend.database.connection import SessionLocal
from backend.models.task import Task

from backend.rl.scheduler import (
    IST,
    STUDY_START_HOUR,
    STUDY_END_HOUR,
    MAX_DAILY_MINUTES,
    normalize_ist,
    move_to_study_window
)


def move_to_valid_window(
    candidate: datetime,
    duration_minutes: int,
    daily_minutes: int = MAX_DAILY_MINUTES
) -> datetime:

    return move_to_study_window(
        candidate=candidate,
        duration_minutes=duration_minutes,
        daily_minutes=daily_minutes
    )


def find_available_slot(
    user_id: int,
    proposed_start: datetime,
    duration_minutes: int = 60,
    exclude_task_id: int | None = None,
    db=None,
    daily_minutes: int = MAX_DAILY_MINUTES
) -> datetime:

    candidate = move_to_valid_window(
        candidate=proposed_start,
        duration_minutes=duration_minutes,
        daily_minutes=daily_minutes
    )

    close_db = db is None

    if close_db:
        db = SessionLocal()

    try:

        db.flush()

        query = db.query(Task).filter(
            Task.user_id == user_id,
            Task.status.in_([
                "pending",
                "in_progress"
            ]),
            Task.scheduled_at.isnot(None)
        )

        if exclude_task_id is not None:

            query = query.filter(
                Task.id != exclude_task_id
            )

        existing_tasks = query.all()

        while True:

            candidate = move_to_valid_window(
                candidate=candidate,
                duration_minutes=duration_minutes,
                daily_minutes=daily_minutes
            )

            candidate_end = candidate + timedelta(
                minutes=duration_minutes
            )

            conflict_end = None

            for existing_task in existing_tasks:

                existing_start = normalize_ist(
                    existing_task.scheduled_at
                )

                existing_duration = (
                    existing_task.duration_minutes or 60
                )

                existing_end = (
                    existing_start + timedelta(
                        minutes=existing_duration
                    )
                )

                if (
                    candidate < existing_end
                    and candidate_end > existing_start
                ):

                    if (
                        conflict_end is None
                        or existing_end > conflict_end
                    ):
                        conflict_end = existing_end

            if conflict_end is None:
                return candidate

            candidate = conflict_end

    finally:

        if close_db:
            db.close()