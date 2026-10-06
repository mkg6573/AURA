def build_state(
    task_type: str,
    difficulty: str,
    available_time: str,
    deadline: str,
    success_rate: float
):
    return {
        "task_type": task_type,
        "difficulty": difficulty,
        "available_time": available_time,
        "deadline": deadline,
        "success_rate": success_rate
    }