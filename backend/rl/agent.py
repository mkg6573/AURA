from backend.rl.decision import make_decision
from backend.rl.state import build_task_state
from backend.rl.user_stats import calculate_success_rate
from backend.database.connection import SessionLocal
from backend.models.task import Task
from backend.rl.state import build_task_state

def choose_task_action(
    user_id: int,
    task,
    available_time: str,
    difficulty: str = "medium"
):
    success_rate = calculate_success_rate(user_id)

    state = build_task_state(
        task=task,
        available_time=available_time,
        success_rate=success_rate,
        difficulty=difficulty
    )

    decision = make_decision(
        user_id=user_id,
        state=state
    )

    # Update only the RL action in the database
    db = SessionLocal()

    try:
        db_task = db.query(Task).filter(
            Task.id == task.id,
            Task.user_id == user_id
        ).first()

        if db_task is None:
            raise ValueError("Task not found for this user")

        db_task.rl_action = decision["action"]
        db_task.rl_state = decision["state"]

        db.commit()

        db.refresh(db_task)

        print("RL action saved:", db_task.rl_action)
        print("RL state saved:", db_task.rl_state)
        print("Task ID:", db_task.id)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    return decision