from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.agent import choose_task_action

TASK_ID = 367

db = SessionLocal()

try:
    # Find the task without assuming its owner ID.
    task = db.query(Task).filter(
        Task.id == TASK_ID
    ).first()

    if task is None:
        print("Task 367 was not found in the connected database.")
    else:
        user_id = task.user_id

        print("Task found!")
        print("Task ID:", task.id)
        print("Owner ID:", user_id)
        print("Current RL action:", task.rl_action)

        # Assign an RL action using the existing agent.
        decision = choose_task_action(
            user_id=user_id,
            task=task,
            available_time=task.available_time or "2 hours",
            difficulty=task.difficulty or "medium"
        )

        db.refresh(task)

        print("Selected action:", decision["action"])
        print("State key:", decision["state_key"])
        print("Saved RL action:", task.rl_action)

finally:
    db.close()