from backend.database.experience_repository import create_experience


def record_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float
):
    """
    Store one RL experience in the database.
    """

    experience = create_experience(
        user_id=user_id,
        task_id=task_id,
        state=state,
        action=action,
        reward=reward
    )

    return experience