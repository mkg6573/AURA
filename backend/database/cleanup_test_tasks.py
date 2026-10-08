from backend.database.task_repository import delete_test_tasks


if __name__ == "__main__":
    deleted = delete_test_tasks(user_id=1)

    print("\n===== TEST TASK CLEANUP =====")
    print("Deleted tasks:", deleted)