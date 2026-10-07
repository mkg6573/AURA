from backend.database.task_repository import create_subtask


def execute_action(task, action: str, user_id: int):

    if action == "schedule_task":
        return {
            "action": action,
            "message": f"Task '{task.title}' has been scheduled."
        }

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
            "message": f"Task '{task.title}' has been split into two subtasks.",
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

    elif action == "increase_duration":
        return {
            "action": action,
            "message": f"Increase the study duration for '{task.title}'."
        }

    elif action == "decrease_duration":
        return {
            "action": action,
            "message": f"Decrease the study duration for '{task.title}'."
        }

    elif action == "reschedule_task":
        return {
            "action": action,
            "message": f"Task '{task.title}' should be rescheduled."
        }

    else:
        raise ValueError(f"Invalid action: {action}")