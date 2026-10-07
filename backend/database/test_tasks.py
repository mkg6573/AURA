from backend.database.task_repository import get_tasks


if __name__ == "__main__":

    tasks = get_tasks(user_id=1)

    print("\n===== STORED AURA TASKS =====")

    for task in tasks:

        print(f"\nID: {task.id}")
        print(f"Title: {task.title}")
        print(f"Description: {task.description}")
        print(f"Status: {task.status}")
        print(f"Priority: {task.priority}")