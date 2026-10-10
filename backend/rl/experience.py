from backend.database.experience_repository import create_experience


def record_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float,
    db=None
):
    """
    Store one RL experience in the database.

    If a database session is provided, the caller
    manages the transaction.
    """

    experience = create_experience(
        user_id=user_id,
        task_id=task_id,
        state=state,
        action=action,
        reward=reward,
        db=db
    )

    return experience