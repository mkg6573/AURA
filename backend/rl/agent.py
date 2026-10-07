from backend.rl.decision import make_decision
from backend.rl.state import build_state


def choose_task_action(
    user_id: int,
    task_type: str,
    difficulty: str,
    available_time: str,
    deadline: str,
    success_rate: float
):
    state = build_state(
        task_type=task_type,
        difficulty=difficulty,
        available_time=available_time,
        deadline=deadline,
        success_rate=success_rate
    )

    decision = make_decision(
        user_id=user_id,
        state=state
    )

    return decision