from backend.database.experience_repository import create_experience


def record_experience(
    user_id: int,
    task_id: int,
    state: dict,
    action: str,
    reward: float,
    outcome_id: int | None = None,
    db=None,
):
    experience_data = {
        "user_id": user_id,
        "task_id": task_id,
        "state": state,
        "action": action,
        "reward": reward,
        "db": db,
    }

    # Only pass outcome_id when it is explicitly provided.
    # This preserves compatibility with existing callers and tests.
    if outcome_id is not None:
        experience_data["outcome_id"] = outcome_id

    print(
    f"[DEBUG] record_experience received outcome_id: "
    f"{experience_data.get('outcome_id')}"
    )
    
    return create_experience(**experience_data)