from backend.database.experience_repository import delete_experiences_by_task


if __name__ == "__main__":
    deleted = delete_experiences_by_task(
        user_id=3,
        task_id=999
    )

    print("\n===== CLEANUP =====")
    print("Deleted experiences:", deleted)