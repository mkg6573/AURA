from backend.database.experience_repository import create_experience
def record_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float,
    outcome_id: int | None = None,
    db=None
):