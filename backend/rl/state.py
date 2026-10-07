def build_task_state(
    task,
    available_time: str,
    success_rate: float
):
    """
    Build an RL state from a real AURA task.
    """

    return {
        "task_id": task.id,
        "task_title": task.title,
        "priority": task.priority,
        "status": task.status,
        "deadline": task.deadline,
        "available_time": available_time,
        "success_rate": success_rate
    }