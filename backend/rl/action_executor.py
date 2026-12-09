from datetime import datetime

from backend.database.task_repository import (
    create_subtask,
    schedule_task,
    update_task_duration
)

from backend.rl.scheduler import (
    choose_schedule_time,
    parse_available_minutes
)

from backend.rl.scheduling_conflicts import (
    find_available_slot
)


def execute_action(
    task,
    action: str,
    user_id: int,
    scheduled_at: datetime | None = None,
    last_scheduled_at: datetime | None = None,
    db=None
):

    session_kwargs = {}

    if db is not None:
        session_kwargs["db"] = db

    # ==========================================
    # 1. Schedule or Reschedule Task
    # ==========================================

    if action in [
        "schedule_task",
        "reschedule_task"
    ]:

        daily_minutes = parse_available_minutes(
            getattr(task, "available_time", None)
        )

        duration = (
            task.duration_minutes
            if task.duration_minutes is not None
            else min(60, daily_minutes)
        )

        if duration <= 0:
            raise ValueError(
                "Task duration must be greater than zero"
            )

        duration = min(duration, daily_minutes)

        if scheduled_at is None:

            scheduled_at = choose_schedule_time(
                duration_minutes=duration,
                preferred_hour=18,
                last_scheduled_at=last_scheduled_at,
                daily_minutes=daily_minutes
            )

        scheduled_at = find_available_slot(
            user_id=user_id,
            proposed_start=scheduled_at,
            duration_minutes=duration,
            exclude_task_id=task.id,
            daily_minutes=daily_minutes,
            **session_kwargs
        )

        # Persist the actual task duration.
        updated_task = update_task_duration(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=duration,
            **session_kwargs
        )

        if updated_task is None:
            raise ValueError("Task not found")

        # Persist the scheduled time.
        updated_task = schedule_task(
            task_id=task.id,
            user_id=user_id,
            scheduled_at=scheduled_at,
            **session_kwargs
        )

        if updated_task is None:
            raise ValueError("Task not found")

        action_message = (
            "rescheduled"
            if action == "reschedule_task"
            else "scheduled"
        )

        return {
            "action": action,
            "message": (
                f"Task '{task.title}' "
                f"{action_message} for "
                f"{updated_task.scheduled_at}"
            ),
            "scheduled_at": updated_task.scheduled_at,
            "duration_minutes": duration,
            "daily_available_minutes": daily_minutes
        }

    # ==========================================
    # 2. Split Task
    # ==========================================

    elif action == "split_task":

        task_title = (task.title or "").strip()

        if not task_title:
            raise ValueError(
                "Cannot split a task without a title"
            )

        task_description = (
            task.description or task_title
        )

        # Respect the database title length limit.
        part1_title = f"{task_title[:246]} - Part 1"
        part2_title = f"{task_title[:246]} - Part 2"

        # Create preparation subtask.
        subtask1 = create_subtask(
            user_id=user_id,
            parent_task_id=task.id,
            title=part1_title,
            description=(
                f"Preparation and understanding: "
                f"Review the requirements for "
                f"{task_description}. "
                "Identify the necessary concepts, "
                "resources and implementation steps."
            ),
            **session_kwargs
        )

        if subtask1 is None:
            raise ValueError(
                "Failed to create the first subtask"
            )

        # Create implementation subtask.
        subtask2 = create_subtask(
            user_id=user_id,
            parent_task_id=task.id,
            title=part2_title,
            description=(
                f"Implementation and verification: "
                f"Complete the practical work for "
                f"{task_description}. "
                "Test the result and review any mistakes."
            ),
            **session_kwargs
        )

        if subtask2 is None:
            raise ValueError(
                "Failed to create the second subtask"
            )

        return {
            "action": action,
            "message": (
                f"Task '{task_title}' has been "
                "split into two subtasks."
            ),
            "subtasks": [
                {
                    "id": subtask1.id,
                    "title": subtask1.title
                },
                {
                    "id": subtask2.id,
                    "title": subtask2.title
                }
            ]
        }

    # ==========================================
    # 3. Increase or Decrease Duration
    # ==========================================

    elif action in [
        "increase_duration",
        "decrease_duration"
    ]:

        daily_minutes = parse_available_minutes(
            getattr(task, "available_time", None)
        )

        current_duration = (
            task.duration_minutes
            if task.duration_minutes is not None
            else min(60, daily_minutes)
        )

        if current_duration <= 0:
            raise ValueError(
                "Task duration must be greater than zero"
            )

        if action == "increase_duration":

            new_duration = min(
                daily_minutes,
                current_duration + 30
            )

        else:

            new_duration = min(
                daily_minutes,
                max(1, current_duration - 30)
            )

        existing_start = getattr(
            task,
            "scheduled_at",
            None
        )

        # Check scheduling conflicts if the task
        # already has a scheduled time.
        if existing_start is not None:

            new_start = find_available_slot(
                user_id=user_id,
                proposed_start=existing_start,
                duration_minutes=new_duration,
                exclude_task_id=task.id,
                daily_minutes=daily_minutes,
                **session_kwargs
            )

        else:
            new_start = None

        # Persist the adjusted duration.
        updated_task = update_task_duration(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=new_duration,
            **session_kwargs
        )

        if updated_task is None:
            raise ValueError("Task not found")

        # Update the scheduled time when necessary.
        if new_start is not None:

            updated_task = schedule_task(
                task_id=task.id,
                user_id=user_id,
                scheduled_at=new_start,
                **session_kwargs
            )

            if updated_task is None:
                raise ValueError("Task not found")

        duration_message = (
            "increased"
            if new_duration > current_duration
            else "decreased"
            if new_duration < current_duration
            else "unchanged"
        )

        return {
            "action": action,
            "message": (
                f"Duration for '{task.title}' "
                f"{duration_message} "
                f"to {new_duration} minutes."
            ),
            "old_duration_minutes": current_duration,
            "new_duration_minutes": new_duration,
            "scheduled_at": new_start
        }

    # ==========================================
    # 4. Invalid Action
    # ==========================================

    else:

        raise ValueError(
            f"Invalid action: {action}"
        )