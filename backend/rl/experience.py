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
    """
    Store one RL experience associated with a task outcome.

    If a database session is provided, the caller manages
    the transaction.
    """

    return create_experience(
        user_id=user_id,
        task_id=task_id,
        state=state,
        action=action,
        reward=reward,
        outcome_id=outcome_id,
        db=db
    )