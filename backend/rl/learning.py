from backend.rl.experience import record_experience


def learn_from_outcome(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float
):
    experience = record_experience(
        user_id=user_id,
        task_id=task_id,
        state=state,
        action=action,
        reward=reward
    )

    return experience