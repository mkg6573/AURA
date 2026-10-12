def build_task_state(
    task,
    available_time: str,
    success_rate: float,
    difficulty: str = "medium"
):
    return {
        "task_id": task.id,
        "task_title": task.title,
        "priority": task.priority,
        "status": task.status,
        "deadline": task.deadline,
        "available_time": available_time,
        "success_rate": success_rate,
        "difficulty": difficulty
    }


def state_to_features(state: dict):
    difficulty_map = {
        "easy": 0.0,
        "medium": 0.5,
        "hard": 1.0
    }

    difficulty = (state.get("difficulty") or "medium").lower()

    # Handle missing, empty, or None values.
    available_time = state.get("available_time") or ""
    available_hours = 0.0

    if "hour" in available_time.lower():
        try:
            available_hours = float(available_time.split()[0])
        except (ValueError, IndexError):
            available_hours = 0.0

    return [
        difficulty_map.get(difficulty, 0.5),
        state.get("success_rate", 0.0) or 0.0,
        available_hours
    ]


def get_state_key(state: dict):
    difficulty = (state.get("difficulty") or "medium").lower()

    success_rate = state.get("success_rate", 0.0) or 0.0

    if success_rate < 0.4:
        success_level = "low"
    elif success_rate < 0.7:
        success_level = "medium"
    else:
        success_level = "high"

    # Handle missing, empty, or None values.
    available_time = state.get("available_time") or ""
    available_hours = 0.0

    if "hour" in available_time.lower():
        try:
            available_hours = float(available_time.split()[0])
        except (ValueError, IndexError):
            available_hours = 0.0

    if available_hours <= 1:
        time_level = "low"
    elif available_hours <= 3:
        time_level = "medium"
    else:
        time_level = "high"

    return f"{difficulty}_{success_level}_{time_level}"