from backend.database.task_repository import update_task_status

if __name__ == "__main__":

    task = update_task_status(
        task_id=7,
        status="completed"
    )

    if task:
        print("\n===== UPDATED TASK =====")
        print("ID:", task.id)
        print("Title:", task.title)
        print("Status:", task.status)
    else:
        print("Task not found ❌")