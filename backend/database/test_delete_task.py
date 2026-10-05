from backend.database.task_repository import delete_task

if __name__ == "__main__":

    task_id = 5

    result = delete_task(task_id)

    if result:
        print(f"Task {task_id} deleted successfully ✅")
    else:
        print("Task not found ❌")