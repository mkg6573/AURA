from datetime import datetime

from backend.database.task_repository import (
    create_subtask,
    schedule_task,
    update_task_duration
)

from backend.rl.scheduler import choose_schedule_time


def execute_action(
    task,
    action: str,
    user_id: int,
    scheduled_at: datetime | None = None,
    last_scheduled_at: datetime | None = None
):

    # --------------------------------
    # Schedule Task
    # --------------------------------
    if action == "schedule_task":

        if scheduled_at is None:
            scheduled_at = choose_schedule_time(
                duration_minutes=task.duration_minutes or 60,
                preferred_hour=18,
                last_scheduled_at=last_scheduled_at
            )

        updated_task = schedule_task(
            task_id=task.id,
            user_id=user_id,
            scheduled_at=scheduled_at
        )

        if updated_task is None:
            raise ValueError("Task not found")

        return {
            "action": action,
            "message": (
                f"Task '{task.title}' scheduled for "
                f"{updated_task.scheduled_at}"
            ),
            "scheduled_at": updated_task.scheduled_at
        }

    # --------------------------------
    # Split Task
    # --------------------------------
    elif action == "split_task":

        subtask1 = create_subtask(
            user_id=user_id,
            parent_task_id=task.id,
            title=f"{task.title} - Part 1",
            description=f"First part of: {task.description}"
        )

        subtask2 = create_subtask(
            user_id=user_id,
            parent_task_id=task.id,
            title=f"{task.title} - Part 2",
            description=f"Second part of: {task.description}"
        )

        if subtask1 is None or subtask2 is None:
            raise ValueError("Parent task not found")

        return {
            "action": action,
            "message": (
                f"Task '{task.title}' has been split "
                "into two subtasks."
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

    # --------------------------------
    # Increase Duration
    # --------------------------------
    elif action == "increase_duration":

        current_duration = task.duration_minutes

        if current_duration is None:
            current_duration = 60

        new_duration = current_duration + 30

        updated_task = update_task_duration(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=new_duration
        )

        if updated_task is None:
            raise ValueError("Task not found")

        return {
            "action": action,
            "message": (
                f"Duration for '{task.title}' increased."
            ),
            "old_duration_minutes": current_duration,
            "new_duration_minutes": updated_task.duration_minutes
        }

    # --------------------------------
    # Decrease Duration
    # --------------------------------
    elif action == "decrease_duration":

        current_duration = task.duration_minutes

        if current_duration is None:
            current_duration = 60

        new_duration = max(30, current_duration - 30)

        updated_task = update_task_duration(
            task_id=task.id,
            user_id=user_id,
            duration_minutes=new_duration
        )

        if updated_task is None:
            raise ValueError("Task not found")

        return {
            "action": action,
            "message": (
                f"Duration for '{task.title}' decreased."
            ),
            "old_duration_minutes": current_duration,
            "new_duration_minutes": updated_task.duration_minutes
        }

    # --------------------------------
    # Reschedule Task
    # --------------------------------
    elif action == "reschedule_task":

        if scheduled_at is None:
            scheduled_at = choose_schedule_time(
                duration_minutes=task.duration_minutes or 60,
                preferred_hour=18,
                last_scheduled_at=last_scheduled_at
            )

        updated_task = schedule_task(
            task_id=task.id,
            user_id=user_id,
            scheduled_at=scheduled_at
        )

        if updated_task is None:
            raise ValueError("Task not found")

        return {
            "action": action,
            "message": (
                f"Task '{task.title}' rescheduled for "
                f"{updated_task.scheduled_at}"
            ),
            "scheduled_at": updated_task.scheduled_at
        }

    # --------------------------------
    # Invalid Action
    # --------------------------------
    else:

        raise ValueError(
            f"Invalid action: {action}"
        )