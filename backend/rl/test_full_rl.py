from backend.database.task_repository import save_tasks


if __name__ == "__main__":

    tasks = [
        {
            "title": "Test easy task",
            "description": "Testing difficulty storage",
            "difficulty": "easy"
        },
        {
            "title": "Test hard task",
            "description": "Testing difficulty storage",
            "difficulty": "hard"
        }
    ]

    saved_tasks = save_tasks(
        tasks=tasks,
        user_id=1
    )

    print("\n===== DIFFICULTY DATABASE TEST =====")

    for task in saved_tasks:
        print(
            "ID:", task.id,
            "| Title:", task.title,
            "| Difficulty:", task.difficulty
        )