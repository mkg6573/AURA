from backend.rl.decision import make_decision
from backend.rl.state import build_task_state
from backend.rl.user_stats import calculate_success_rate
from backend.database.connection import SessionLocal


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

    # Save RL action to the task
    db = SessionLocal()

    try:
        task.rl_action = decision["action"]

        db.merge(task)
        db.commit()

    finally:
        db.close()

    return decision