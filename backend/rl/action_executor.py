from datetime import datetime

from backend.database.task_repository import (
    create_subtask,
    schedule_task,
    update_task_duration
)

from backend.rl.scheduler import choose_schedule_time
from backend.rl.scheduling_conflicts import find_available_slot


def execute_action(
    task,
    action: str,
    user_id: int,
    scheduled_at: datetime | None = None,
    last_scheduled_at: datetime | None = None,
    db=None
):

    # ==========================================
    # 1. Schedule Task
    # ==========================================
    if action == "schedule_task":

        duration = task.duration_minutes or 60

        if duration <= 0:
            raise ValueError(
                "Task duration must be greater than zero"
            )

        if scheduled_at is None:
            scheduled_at = choose_schedule_time(
                duration_minutes=duration,
                preferred_hour=18,
                last_scheduled_at=last_scheduled_at
            )

        # Find an available slot using shared session.
        slot_kwargs = {
            "user_id": user_id,
            "proposed_start": scheduled_at,
            "duration_minutes": duration
        }

        if db is not None:
            slot_kwargs["db"] = db

        scheduled_at = find_available_slot(**slot_kwargs)

        schedule_kwargs = {
            "task_id": task.id,
            "user_id": user_id,
            "scheduled_at": scheduled_at
        }

        if db is not None:
            schedule_kwargs["db"] = db

        updated_task = schedule_task(**schedule_kwargs)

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

    # ==========================================
    # 2. Split Task
    # ==========================================
    elif action == "split_task":

        task_title = (task.title or "").strip()

        if not task_title:
            raise ValueError(
                "Cannot split a task without a title"
            )

        # Keep the part number visible within the task title column.
        part_title = task_title[:255 - len(" - Part 1")].rstrip()
        part1_title = f"{part_title} - Part 1"
        part2_title = f"{part_title} - Part 2"

        task_description = (
            task.description or task_title
        )

        # Create first subtask.
        subtask1_kwargs = {
            "user_id": user_id,
            "parent_task_id": task.id,
            "title": part1_title,
            "description": f"First part of: {task_description}"
        }

        if db is not None:
            subtask1_kwargs["db"] = db

        subtask1 = create_subtask(**subtask1_kwargs)

        if subtask1 is None:
            raise ValueError(
                "Failed to create the first subtask"
            )

        # Create second subtask.
        subtask2_kwargs = {
            "user_id": user_id,
            "parent_task_id": task.id,
            "title": part2_title,
            "description": f"Second part of: {task_description}"
        }

        if db is not None:
            subtask2_kwargs["db"] = db

        subtask2 = create_subtask(**subtask2_kwargs)

        if subtask2 is None:
            raise ValueError(
                "Failed to create the second subtask"
            )

        result = {
            "action": action,
            "message": (
                f"Task '{task_title}' has been split "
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

        # Diagnostic output.
        print("\n===== ACTION EXECUTOR DEBUG =====")
        print("Expected Part 1:", repr(part1_title))
        print("Actual Subtask 1:", repr(subtask1.title))
        print("Expected Part 2:", repr(part2_title))
        print("Actual Subtask 2:", repr(subtask2.title))
        print("Complete result:", repr(result))

        # Validate first title.
        if result["subtasks"][0]["title"] != part1_title:
            raise ValueError(
                f"First subtask title mismatch: "
                f"expected {part1_title!r}, "
                f"got {result['subtasks'][0]['title']!r}"
            )

        # Validate second title.
        if result["subtasks"][1]["title"] != part2_title:
            raise ValueError(
                f"Second subtask title mismatch: "
                f"expected {part2_title!r}, "
                f"got {result['subtasks'][1]['title']!r}"
            )

        return result

    # ==========================================
    # 3. Increase Duration
    # ==========================================
    elif action == "increase_duration":

        current_duration = task.duration_minutes or 60
        new_duration = current_duration + 30

        duration_kwargs = {
            "task_id": task.id,
            "user_id": user_id,
            "duration_minutes": new_duration
        }

        if db is not None:
            duration_kwargs["db"] = db

        updated_task = update_task_duration(**duration_kwargs)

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

    # ==========================================
    # 4. Decrease Duration
    # ==========================================
    elif action == "decrease_duration":

        current_duration = task.duration_minutes or 60
        new_duration = max(30, current_duration - 30)

        duration_kwargs = {
            "task_id": task.id,
            "user_id": user_id,
            "duration_minutes": new_duration
        }

        if db is not None:
            duration_kwargs["db"] = db

        updated_task = update_task_duration(**duration_kwargs)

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

    # ==========================================
    # 5. Reschedule Task
    # ==========================================
    elif action == "reschedule_task":

        duration = task.duration_minutes or 60

        if duration <= 0:
            raise ValueError(
                "Task duration must be greater than zero"
            )

        if scheduled_at is None:
            scheduled_at = choose_schedule_time(
                duration_minutes=duration,
                preferred_hour=18,
                last_scheduled_at=last_scheduled_at
            )

        # Find an available slot using shared session.
        slot_kwargs = {
            "user_id": user_id,
            "proposed_start": scheduled_at,
            "duration_minutes": duration,
            "exclude_task_id": task.id
        }

        if db is not None:
            slot_kwargs["db"] = db

        scheduled_at = find_available_slot(**slot_kwargs)

        schedule_kwargs = {
            "task_id": task.id,
            "user_id": user_id,
            "scheduled_at": scheduled_at
        }

        if db is not None:
            schedule_kwargs["db"] = db

        updated_task = schedule_task(**schedule_kwargs)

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

    # ==========================================
    # Invalid Action
    # ==========================================
    else:
        raise ValueError(
            f"Invalid action: {action}"
        )