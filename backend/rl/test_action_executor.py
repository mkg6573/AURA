from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.action_executor import execute_action


db = SessionLocal()

try:
    task = db.query(Task).filter(Task.user_id == 1).first()

    if task is None:
        print("No task found")
    else:
        print("Parent Task ID:", task.parent_task_id)
        result = execute_action(
            task=task,
            action="split_task",
            user_id=1
        )

        print("\n===== ACTION EXECUTION =====")
        print("Task:", task.title)
        print("Action:", task.rl_action)
        print("Result:", result["message"])

        print("\n===== SUBTASKS =====")

        for subtask in result["subtasks"]:
            print("Subtask ID:", subtask["id"])
            print("Title:", subtask["title"])

finally:
    db.close()