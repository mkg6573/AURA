def test_database_isolation(test_db):

    from backend.models.task import Task

    task = Task(
        user_id=999,
        title="SQLite Integration Test",
        description="Testing isolated database",
    )

    test_db.add(task)
    test_db.commit()

    saved_task = test_db.query(Task).filter(
        Task.user_id == 999
    ).first()

    assert saved_task is not None
    assert saved_task.title == "SQLite Integration Test"

    print("SQLite database isolation test passed!")