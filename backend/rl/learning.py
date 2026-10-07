from backend.rl.experience import record_experience


def learn_from_outcome(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    result: str
):
    """
    Convert a task outcome into a reward
    and store the RL experience.
    """

    rewards = {
        "completed": 1.0,
        "failed": -1.0,
        "skipped": -0.5
    }

    if result not in rewards:
        raise ValueError(
            f"Invalid result: {result}"
        )

    reward = rewards[result]

    experience = record_experience(
        user_id=user_id,
        task_id=task_id,
        state=state,
        action=action,
        reward=reward
    )

    return experience